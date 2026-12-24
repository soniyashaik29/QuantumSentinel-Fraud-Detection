"use strict";

const API_BASE = "https://quantumsentinel-fraud-detection.onrender.com/api";
const STORAGE_TOKEN = "quantumsentinel_token";
const STORAGE_USER = "quantumsentinel_user";

const $ = (id) => document.getElementById(id);

function readStoredUser() {
    try {
        const saved = localStorage.getItem(STORAGE_USER);
        return saved ? JSON.parse(saved) : null;
    } catch (error) {
        console.warn("Stored user data was invalid and has been cleared.", error);
        localStorage.removeItem(STORAGE_USER);
        return null;
    }
}

let authToken = localStorage.getItem(STORAGE_TOKEN);
let currentUser = readStoredUser();
let transactionData = [];
let batchData = null;

const FEATURE_NAMES = [
    "Time",
    ...Array.from({ length: 28 }, (_, index) => `V${index + 1}`),
    "Amount"
];

function escapeHTML(value) {
    return String(value ?? "").replace(/[&<>"']/g, (char) => ({
        "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#039;"
    })[char]);
}

function showMessage(elementId, message, type = "error") {
    const element = $(elementId);
    if (!element) return;
    element.textContent = message;
    element.classList.remove("error", "success");
    element.classList.add("auth-message", type);
    element.hidden = false;
}

function clearMessage(elementId) {
    const element = $(elementId);
    if (!element) return;
    element.textContent = "";
    element.classList.remove("error", "success");
    element.hidden = true;
}

function setLoading(button, loading, loadingText = "Please wait...") {
    if (!button) return;
    if (loading) {
        if (!button.dataset.originalText) button.dataset.originalText = button.textContent.trim();
        button.disabled = true;
        button.textContent = loadingText;
    } else {
        button.disabled = false;
        button.textContent = button.dataset.originalText || "Submit";
        delete button.dataset.originalText;
    }
}

async function apiRequest(path, options = {}) {
    const headers = new Headers(options.headers || {});
    if (authToken) headers.set("Authorization", `Bearer ${authToken}`);

    const isFormData = typeof FormData !== "undefined" && options.body instanceof FormData;
    if (options.body && !isFormData) headers.set("Content-Type", "application/json");

    let response;
    try {
        response = await fetch(`${API_BASE}${path}`, { ...options, headers });
    } catch (error) {
    console.error("Backend connection error:", error);

    throw new Error(
        "Unable to connect to QuantumSentinel backend. Please check your internet connection or try again."
    );
}

    const contentType = response.headers.get("content-type") || "";
    let data;
    if (contentType.includes("application/json")) {
        data = await response.json();
    } else {
        data = await response.text();
    }

    if (!response.ok) {
        const detail = data && typeof data === "object"
            ? (data.detail || data.message || JSON.stringify(data))
            : data;
        throw new Error(detail || `Request failed (${response.status}).`);
    }
    return data;
}

/* AUTHENTICATION */
function saveSession(data) {
    if (!data?.access_token || !data?.user) {
        throw new Error("The server response did not contain an access token and user profile.");
    }
    authToken = data.access_token;
    currentUser = data.user;
    localStorage.setItem(STORAGE_TOKEN, authToken);
    localStorage.setItem(STORAGE_USER, JSON.stringify(currentUser));
}

function showAuthScreen() {
    $("authContainer").hidden = false;
    $("appContainer").hidden = true;
}

function showAppScreen() {
    $("authContainer").hidden = true;
    $("appContainer").hidden = false;
    updateUserInterface();
    showSection("dashboard");
    loadDashboard();
    loadTransactions();
}

function showLoginPanel() {
    $("loginPanel").hidden = false;
    $("registerPanel").hidden = true;
    clearMessage("loginMessage");
    clearMessage("registerMessage");
}

function showRegisterPanel() {
    $("loginPanel").hidden = true;
    $("registerPanel").hidden = false;
    clearMessage("loginMessage");
    clearMessage("registerMessage");
}

async function handleLogin(event) {
    event.preventDefault();
    clearMessage("loginMessage");

    const email = $("loginEmail").value.trim();
    const password = $("loginPassword").value;
    if (!email || !password) {
        showMessage("loginMessage", "Enter your email and password.");
        return;
    }

    const button = $("loginButton");
    setLoading(button, true, "Logging in...");
    try {
        const data = await apiRequest("/auth/login", {
            method: "POST",
            body: JSON.stringify({ email, password })
        });
        saveSession(data);
        showAppScreen();
    } catch (error) {
        showMessage("loginMessage", error.message);
    } finally {
        setLoading(button, false);
    }
}



async function handleRegister(event) {
    event.preventDefault();
    clearMessage("registerMessage");

    const full_name = $("registerName").value.trim();
    const email = $("registerEmail").value.trim();
    const password = $("registerPassword").value;
    const confirm_password = $("confirmPassword").value;

    if (full_name.length < 2) {
        showMessage("registerMessage", "Please enter your full name.");
        return;
    }

    if (!email || !password || !confirm_password) {
        showMessage("registerMessage", "Please complete all fields.");
        return;
    }

    if (password.length < 8) {
        showMessage("registerMessage", "Password must contain at least 8 characters.");
        return;
    }

    if (password !== confirm_password) {
        showMessage("registerMessage", "Passwords do not match.");
        return;
    }

    const button = $("registerButton");
    setLoading(button, true, "Creating account...");

    try {
        await apiRequest("/auth/register", {
            method: "POST",
            body: JSON.stringify({
                full_name,
                email,
                password,
                confirm_password
            })
        });

        // Clear any existing login session.
        authToken = null;
        currentUser = null;
        transactionData = [];
        batchData = null;

        localStorage.removeItem(STORAGE_TOKEN);
        localStorage.removeItem(STORAGE_USER);

        // Keep the user on the registration screen.
        showAuthScreen();
        showRegisterPanel();

        $("registerForm").reset();

        // Always display the admin approval message.
        showMessage(
            "registerMessage",
            "Account created successfully! Your account is waiting for admin approval. You can log in only after the administrator approves your account.",
            "success"
        );

    } catch (error) {
        showMessage("registerMessage", error.message);
    } finally {
        setLoading(button, false);
    }
}


function logout() {
    authToken = null;
    currentUser = null;
    transactionData = [];
    batchData = null;
    localStorage.removeItem(STORAGE_TOKEN);
    localStorage.removeItem(STORAGE_USER);
    showAuthScreen();
    showLoginPanel();
}

function updateUserInterface() {
    if (!currentUser) return;

    const name = currentUser.full_name || currentUser.email || "User";
    const role = String(currentUser.role || "user").toLowerCase();
    const initials = name.split(/\s+/).filter(Boolean).map(part => part[0]).join("").slice(0, 2).toUpperCase();

    if ($("profileInitials")) $("profileInitials").textContent = initials || "U";
    if ($("headerUserName")) $("headerUserName").textContent = name;
    if ($("headerUserRole")) $("headerUserRole").textContent = role.toUpperCase();
    if ($("welcomeUserName")) $("welcomeUserName").textContent = name;
    if ($("currentDate")) $("currentDate").textContent = new Date().toLocaleDateString(undefined, {
        weekday: "short", year: "numeric", month: "short", day: "numeric"
    });

    const isAdmin = role === "admin";
    if ($("adminNavigation")) $("adminNavigation").hidden = !isAdmin;
}

/* NAVIGATION */
function showSection(sectionName) {
    const target = $(sectionName);
    if (!target) return;

    document.querySelectorAll(".content-section").forEach(section => {
        section.hidden = section.id !== sectionName;
    });

    document.querySelectorAll(".nav-link[data-section]").forEach(link => {
        link.classList.toggle("active", link.dataset.section === sectionName);
    });

    if (sectionName === "dashboard") loadDashboard();
    if (sectionName === "transactions") loadTransactions();
    if (sectionName === "adminDashboard") loadAdminDashboard();
    if (sectionName === "adminUsers") loadAdminUsers();
    if (sectionName === "adminActivity") loadAdminActivity();

    if (window.location.hash !== `#${sectionName}`) {
        history.replaceState(null, "", `#${sectionName}`);
    }
}

function setupNavigation() {
    document.querySelectorAll(".nav-link[data-section]").forEach(link => {
        link.addEventListener("click", event => {
            event.preventDefault();
            const sectionName = link.dataset.section;
            if (sectionName.startsWith("admin") && currentUser?.role?.toLowerCase() !== "admin") {
                return;
            }
            showSection(sectionName);
        });
    });
}

/* DASHBOARD */
function findValue(object, keys, fallback = 0) {
    for (const key of keys) {
        if (object && object[key] !== undefined && object[key] !== null) return object[key];
    }
    return fallback;
}


function updateDashboardCards(dashboard) {
    const total = Number(findValue(
        dashboard,
        ["total_transactions", "totalTransactions"]
    ));

    const fraud = Number(findValue(
        dashboard,
        ["fraud_transactions", "fraud_count", "total_fraud"]
    ));

    const legitimate = Number(findValue(
        dashboard,
        ["legitimate_transactions", "legitimate_count", "total_legitimate"]
    ));

    const needsReview = Number(findValue(
        dashboard,
        ["needs_review", "needsReview", "review_transactions"]
    ));

    const rate = findValue(
        dashboard,
        ["fraud_rate", "fraud_percentage"],
        total ? (fraud / total) * 100 : 0
    );

    if ($("totalTransactions")) {
        $("totalTransactions").textContent = total;
    }

    if ($("fraudTransactions")) {
        $("fraudTransactions").textContent = fraud;
    }

    if ($("legitimateTransactions")) {
        $("legitimateTransactions").textContent = legitimate;
    }

    if ($("needsReview")) {
        $("needsReview").textContent = needsReview;
    }

    if ($("fraudRate")) {
        $("fraudRate").textContent = `${Number(rate).toFixed(2)}%`;
    }
}


async function loadDashboard() {
    if (!authToken) return;
    try {
        const data = await apiRequest("/users/dashboard");
        updateDashboardCards(data.dashboard || data);
    } catch (error) {
        console.error("Dashboard loading failed:", error);
    }
}

/* FEATURE INPUTS + PREDICTION */
function createFeatureInputs() {
    const container = $("featureInputs");
    if (!container || container.dataset.created === "true") return;

    container.innerHTML = FEATURE_NAMES.map(feature => `
        <div class="feature-input">
            <label for="feature_${feature}">${feature}</label>
            <input type="number" step="any" id="feature_${feature}" name="${feature}" value="0" required>
        </div>
    `).join("");
    container.dataset.created = "true";
}

function getPredictionFeatures() {
    const features = {};
    for (const name of FEATURE_NAMES) {
        const input = document.querySelector(`#featureInputs [name="${name}"]`);
        if (!input || input.value.trim() === "") throw new Error(`Enter a value for ${name}.`);
        const value = Number(input.value);
        if (!Number.isFinite(value)) throw new Error(`Invalid value for ${name}.`);
        features[name] = value;
    }
    return features;
}

function normalizeModelResult(result) {
    if (result === null || result === undefined) return null;
    if (typeof result !== "object") return { prediction: result };
    return result;
}

function displayPrediction(data) {
    const container = $("predictionContent");
    if (!container) return;

    const predictions = data.predictions || data.results || data;
    const entries = Object.entries(predictions)
        .filter(([, value]) => value !== null && (typeof value === "object" || typeof value === "number" || typeof value === "boolean"));

    if (!entries.length) {
        container.textContent = JSON.stringify(data, null, 2);
        return;
    }

    container.innerHTML = entries.map(([model, rawResult]) => {
        const result = normalizeModelResult(rawResult);
        const prediction = result.prediction ?? result.label ?? result.class;
        const isFraud = Number(prediction) === 1 || String(prediction).toLowerCase().includes("fraud");
        const label = result.result || result.label_text || (isFraud ? "Fraud" : "Legitimate");
        const probability = result.fraud_probability ?? result.probability;
        const probabilityText = probability !== undefined && probability !== null
            ? `<p>Fraud probability: ${escapeHTML((Number(probability) * 100).toFixed(2))}%</p>`
            : "";
        return `<div class="prediction-card">
            <h4>${escapeHTML(model.replace(/_/g, " ").toUpperCase())}</h4>
            <p class="${isFraud ? "fraud" : "legitimate"}">${escapeHTML(label)}</p>
            ${probabilityText}
        </div>`;
    }).join("");
}

async function handlePrediction(event) {
    event.preventDefault();
    const button = $("analyzeButton");
    try {
        const features = getPredictionFeatures();
        setLoading(button, true, "Analyzing...");
        $("predictionResult").hidden = false;
        $("predictionContent").textContent = "Analyzing transaction...";

        const data = await apiRequest("/predict", {
            method: "POST",
            body: JSON.stringify({ features })
        });
        displayPrediction(data);
        await Promise.allSettled([loadDashboard(), loadTransactions()]);
    } catch (error) {
        $("predictionResult").hidden = false;
        $("predictionContent").textContent = error.message;
    } finally {
        setLoading(button, false);
    }
}

/* TRANSACTION HISTORY */
function getTransactionRows(data) {
    if (Array.isArray(data)) return data;
    return data.transactions || data.results || data.history || [];
}

function formatDate(value) {
    if (!value) return "—";
    const date = new Date(value);
    return Number.isNaN(date.getTime()) ? String(value) : date.toLocaleString();
}

function getTransactionPrediction(transaction) {
    return transaction.prediction_result || transaction.predictions || transaction.model_predictions || {};
}

function modelCell(predictions, keys) {
    for (const key of keys) {
        const result = predictions[key];
        if (result === undefined || result === null) continue;
        const value = typeof result === "object"
            ? (result.result || result.label || result.prediction)
            : result;
        const isFraud = Number(value) === 1 || String(value).toLowerCase().includes("fraud");
        const label = isFraud ? "Fraud" : (Number(value) === 0 || String(value).toLowerCase().includes("legitimate") ? "Legitimate" : value);
        return `<span class="${isFraud ? "fraud" : "legitimate"}">${escapeHTML(label)}</span>`;
    }
    return "—";
}

function renderTransactionTable(transactions) {
    const table = $("transactionTable");
    if (!table) return;

    if (!transactions.length) {
        table.innerHTML = `<tr><td colspan="6">No transactions found.</td></tr>`;
        return;
    }

    table.innerHTML = transactions.map(transaction => {
        const predictions = getTransactionPrediction(transaction);
        const id = transaction.transaction_id || transaction._id || transaction.id || "—";
        const date = transaction.created_at || transaction.timestamp || transaction.createdAt;
        return `<tr>
            <td>${escapeHTML(id)}</td>
            <td>${modelCell(predictions, ["random_forest", "Random Forest", "rf"])}</td>
            <td>${modelCell(predictions, ["xgboost", "XGBoost", "xgb"])}</td>
            <td>${modelCell(predictions, ["classical_rbm", "Classical RBM", "rbm"])}</td>
            <td>${modelCell(predictions, ["quantum_rbm", "Quantum RBM", "quantum_assisted_rbm"])}</td>
            <td>${escapeHTML(formatDate(date))}</td>
        </tr>`;
    }).join("");
}

async function loadTransactions() {
    if (!authToken) return;

    try {
        const data = await apiRequest("/users/transactions");

        transactionData = getTransactionRows(data);

        filterTransactions();

        renderAnalyticsCharts(transactionData);

    } catch (error) {
        console.error("Transaction history loading failed:", error);

        if ($("transactionTable")) {
            $("transactionTable").innerHTML = `
                <tr>
                    <td colspan="10">
                        Unable to load transactions:
                        ${escapeHTML(error.message)}
                    </td>
                </tr>
            `;
        }
    }
}

/* FILE UPLOAD + BATCH ANALYSIS */

function handleFileSelection() {
    const fileInput = $("transactionFile");
    const fileName = $("selectedFileName");
    const uploadMessage = $("uploadMessage");
    const batchArea = $("batchAnalysisArea");

    const file = fileInput?.files?.[0];

    if (fileName) {
        fileName.textContent = file
            ? `Selected: ${file.name} (${(file.size / (1024 * 1024)).toFixed(2)} MB)`
            : "No file selected";
    }

    if (uploadMessage) uploadMessage.hidden = true;
    if (batchArea) batchArea.hidden = true;
}

async function handleUpload(event) {
    event.preventDefault();

    const file = $("transactionFile")?.files?.[0];
    const uploadMessage = $("uploadMessage");
    const uploadContent = $("uploadContent");
    const batchArea = $("batchAnalysisArea");
    const uploadButton = $("uploadButton");

    if (!file) {
        alert("Please select a dataset first.");
        return;
    }

    if (!authToken) {
        alert("Please log in again.");
        return;
    }

    uploadMessage.hidden = false;
    uploadContent.textContent = "Uploading and validating dataset...";
    batchArea.hidden = true;
    uploadButton.disabled = true;

    try {
        const formData = new FormData();
        formData.append("file", file);

        const response = await fetch(`${API_BASE}/uploads/validate`, {
            method: "POST",
            headers: {
                Authorization: `Bearer ${authToken}`
            },
            body: formData
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.detail || "File validation failed.");
        }

        const validation = result.validation;

        uploadContent.textContent =
            `File: ${result.filename}\n` +
            `Total rows: ${validation.total_rows}\n` +
            `Valid rows: ${validation.valid_count}\n` +
            `Invalid rows: ${validation.invalid_count}\n\n` +
            result.message;

        batchArea.hidden = validation.valid_count === 0;

        if ($("uploadSummary")) {
            $("uploadSummary").textContent =
                `${validation.valid_count} valid transactions are ready for batch analysis.`;
        }

        if ($("batchResult")) {
            $("batchResult").hidden = true;
        }

    } catch (error) {
        uploadContent.textContent = error.message;
        batchArea.hidden = true;
    } finally {
        uploadButton.disabled = false;
    }
}

async function handleBatchAnalysis() {
    const file = $("transactionFile")?.files?.[0];
    const resultBox = $("batchResult");
    const resultContent = $("batchResultContent");
    const analyzeButton = $("analyzeBatchButton");

    if (!file) {
        alert("Please select the dataset again.");
        return;
    }

    if (!authToken) {
        alert("Please log in again.");
        return;
    }

    resultBox.hidden = false;
    resultContent.textContent = "Analyzing transactions using all four models...";
    analyzeButton.disabled = true;

    try {
        const formData = new FormData();
        formData.append("file", file);

        const response = await fetch(`${API_BASE}/uploads/analyze`, {
            method: "POST",
            headers: {
                Authorization: `Bearer ${authToken}`
            },
            body: formData
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.detail || "Batch analysis failed.");
        }

        const analysis = result.analysis;
        const validation = result.validation;

        resultContent.textContent =
            `BATCH ANALYSIS COMPLETED\n\n` +
            `File: ${result.upload.filename}\n` +
            `Total rows: ${validation.total_rows}\n` +
            `Valid rows: ${validation.valid_count}\n` +
            `Invalid rows: ${validation.invalid_count}\n\n` +
            `Total transactions: ${analysis.total_transactions}\n` +
            `Successful predictions: ${analysis.successful_predictions}\n` +
            `Failed predictions: ${analysis.failed_predictions}\n` +
            `Analysis ID: ${analysis.analysis_id}\n\n` +
            `RESULT PREVIEW (up to 50 transactions)\n\n` +
            JSON.stringify(analysis.results_preview, null, 2);

        if (typeof loadDashboard === "function") {
            loadDashboard();
        }

        if (typeof loadTransactions === "function") {
            loadTransactions();
        }

    } catch (error) {
        resultContent.textContent = error.message;
    } finally {
        analyzeButton.disabled = false;
    }
}


/* TRANSACTION HISTORY + FRAUD INVESTIGATION */

function getTransactionRows(data) {
    if (Array.isArray(data)) return data;
    return data.transactions || data.results || data.history || [];
}

function formatDate(value) {
    if (!value) return "—";
    const date = new Date(value);
    return Number.isNaN(date.getTime())
        ? String(value)
        : date.toLocaleString();
}

function getTransactionPrediction(transaction) {
    return transaction.prediction_result ||
        transaction.predictions ||
        transaction.model_predictions ||
        {};
}

function getTransactionId(transaction) {
    return String(
        transaction.transaction_id ||
        transaction._id ||
        transaction.id ||
        "—"
    );
}

function getModelOutcome(predictions, keys) {
    for (const key of keys) {
        const raw = predictions?.[key];

        if (raw === undefined || raw === null) continue;

        if (typeof raw === "object" && raw.status === "error") {
            continue;
        }

        const result = typeof raw === "object"
            ? raw
            : { prediction: raw };

        const value =
            result.result ??
            result.label_text ??
            result.label ??
            result.prediction ??
            result.class;

        if (value === undefined || value === null) continue;

        const normalized = String(value).trim().toLowerCase();

        let fraud = null;

        if (
            normalized === "1" ||
            normalized === "1.0" ||
            normalized === "fraud" ||
            normalized === "fraudulent"
        ) {
            fraud = true;
        } else if (
            normalized === "0" ||
            normalized === "0.0" ||
            normalized === "legitimate" ||
            normalized === "normal" ||
            normalized === "non-fraud" ||
            normalized === "non-fraudulent"
        ) {
            fraud = false;
        }

        if (fraud === null) continue;

        const probabilityValue =
            result.fraud_probability ??
            result.probability;

        const probability =
            probabilityValue === undefined ||
            probabilityValue === null ||
            probabilityValue === ""
                ? null
                : Number(probabilityValue);

        return {
            label: fraud ? "Fraud" : "Legitimate",
            fraud,
            probability: Number.isFinite(probability) &&
                probability >= 0 &&
                probability <= 1
                ? probability
                : null,
            raw
        };
    }

    return null;
}


const TRANSACTION_MODELS = [
    {
        name: "Random Forest",
        keys: ["random_forest", "Random Forest", "rf"]
    },
    {
        name: "XGBoost",
        keys: ["xgboost", "XGBoost", "xgb"]
    },
    {
        name: "Classical RBM",
        keys: ["classical_rbm", "Classical RBM", "rbm"]
    },
    {
        name: "Quantum-Assisted RBM",
        keys: [
            "quantum_rbm",
            "Quantum RBM",
            "quantum_assisted_rbm",
            "Quantum-Assisted RBM"
        ]
    }
];

function getAllModelOutcomes(predictions) {
    return TRANSACTION_MODELS.map(model => ({
        name: model.name,
        outcome: getModelOutcome(predictions, model.keys)
    }));
}

function getOverallResult(predictions) {
    const outcomes = getAllModelOutcomes(predictions)
        .map(item => item.outcome)
        .filter(Boolean);

    const fraudVotes = outcomes.filter(item => item.fraud).length;
    const legitimateVotes = outcomes.filter(item => !item.fraud).length;

    if (fraudVotes >= 3) {
        return "Fraud";
    }

    if (legitimateVotes >= 3) {
        return "Legitimate";
    }

    return "Needs Review";
}

function getFraudProbability(predictions) {
    const rf = getModelOutcome(predictions, ["random_forest", "Random Forest", "rf"]);
    const xgb = getModelOutcome(predictions, ["xgboost", "XGBoost", "xgb"]);

    const probabilities = [rf, xgb]
        .filter(Boolean)
        .map(item => item.probability)
        .filter(value => value !== null);

    return probabilities.length ? Math.max(...probabilities) : null;
}
// ===============================
// FRAUD ANALYTICS CHARTS
// ===============================

let fraudDistributionChart = null;
let modelPerformanceChart = null;

function renderAnalyticsCharts(transactions = transactionData) {
    if (typeof Chart === "undefined") return;

    const fraudCanvas = $("fraudDistributionChart");
    const modelCanvas = $("modelPerformanceChart");

    if (!fraudCanvas || !modelCanvas) return;

    let fraudCount = 0;
    let legitimateCount = 0;
    let reviewCount = 0;

    const modelCounts = {
        "Random Forest": { fraud: 0, legitimate: 0 },
        "XGBoost": { fraud: 0, legitimate: 0 },
        "Classical RBM": { fraud: 0, legitimate: 0 },
        "Quantum-Assisted RBM": { fraud: 0, legitimate: 0 }
    };

    transactions.forEach(transaction => {
        const predictions =
            transaction.predictions ||
            transaction.model_predictions ||
            transaction;

        const result = getOverallResult(predictions);

        if (result === "Fraud") fraudCount++;
        else if (result === "Legitimate") legitimateCount++;
        else reviewCount++;

        getAllModelOutcomes(predictions).forEach(model => {
            if (!model.outcome) return;

            if (modelCounts[model.name]) {
                if (model.outcome.fraud) {
                    modelCounts[model.name].fraud++;
                } else {
                    modelCounts[model.name].legitimate++;
                }
            }
        });
    });

    if (fraudDistributionChart) {
        fraudDistributionChart.destroy();
    }

    fraudDistributionChart = new Chart(fraudCanvas, {
        type: "doughnut",
        data: {
            labels: ["Fraud", "Legitimate", "Needs Review"],
            datasets: [{
                data: [fraudCount, legitimateCount, reviewCount],
                backgroundColor: ["#ef4444", "#22c55e", "#f59e0b"],
                borderWidth: 0
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false
        }
    });

    if (modelPerformanceChart) {
        modelPerformanceChart.destroy();
    }

    modelPerformanceChart = new Chart(modelCanvas, {
        type: "bar",
        data: {
            labels: Object.keys(modelCounts),
            datasets: [
                {
                    label: "Fraud",
                    data: Object.values(modelCounts).map(item => item.fraud),
                    backgroundColor: "#ef4444"
                },
                {
                    label: "Legitimate",
                    data: Object.values(modelCounts).map(item => item.legitimate),
                    backgroundColor: "#22c55e"
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: { beginAtZero: true }
            }
        }
    });
}
function getRiskLevel(predictions) {
    const probability = getFraudProbability(predictions);

    if (probability === null) return "Unavailable";
    if (probability >= 0.85) return "Critical";
    if (probability >= 0.60) return "High";
    if (probability >= 0.30) return "Medium";

    return "Low";
}

function modelCell(predictions, keys) {
    const outcome = getModelOutcome(predictions, keys);

    if (!outcome) {
        return `<span class="risk-unavailable">Unavailable</span>`;
    }

    return `<span class="${outcome.fraud ? "fraud" : "legitimate"}">
        ${escapeHTML(outcome.label)}
    </span>`;
}

function getTransactionAmount(transaction) {
    const data = transaction.transaction_data || transaction.features || {};
    const amount = Number(data.Amount ?? transaction.Amount ?? transaction.amount);

    return Number.isFinite(amount) ? amount : null;
}

function formatAmount(amount) {
    if (amount === null) return "—";

    return amount.toLocaleString("en-IN", {
        minimumFractionDigits: 2,
        maximumFractionDigits: 2
    });
}



function getFilteredTransactions() {
    const search = ($("transactionSearch")?.value || "")
        .trim()
        .toLowerCase();

    const filter = $("transactionFilter")?.value || "all";
    const sort = $("transactionSort")?.value || "newest";

    const filtered = transactionData.filter(transaction => {
        const predictions = getTransactionPrediction(transaction);

        const id = getTransactionId(transaction).toLowerCase();

        const amount = String(
            getTransactionAmount(transaction) ?? ""
        ).toLowerCase();

        const matchesSearch =
            !search ||
            id.includes(search) ||
            amount.includes(search);

        const overall = getOverallResult(predictions).toLowerCase();

        const matchesFilter =
            filter === "all" ||
            (filter === "fraud" && overall === "fraud") ||
            (filter === "legitimate" && overall === "legitimate") ||
            (filter === "needs-review" && overall === "needs review");

        return matchesSearch && matchesFilter;
    });

    filtered.sort((a, b) => {
        const amountA = Number(getTransactionAmount(a)) || 0;
        const amountB = Number(getTransactionAmount(b)) || 0;

        const dateA = new Date(
            a.created_at || a.timestamp || a.createdAt || 0
        ).getTime();

        const dateB = new Date(
            b.created_at || b.timestamp || b.createdAt || 0
        ).getTime();

        switch (sort) {
            case "oldest":
                return dateA - dateB;

            case "highest":
                return amountB - amountA;

            case "lowest":
                return amountA - amountB;

            case "newest":
            default:
                return dateB - dateA;
        }
    });

    return filtered;
}




function renderTransactionTable(transactions) {
    const table = $("transactionTable");
    if (!table) return;

    const countElement = $("transactionCount");

    if (countElement) {
        countElement.textContent =
            `Showing ${transactions.length} of ${transactionData.length} transactions`;
    }

    if (!transactions.length) {
        table.innerHTML = `
            <tr>
                <td colspan="10">No matching transactions found.</td>
            </tr>
        `;
        return;
    }

    table.innerHTML = transactions.map(transaction => {
        const predictions = getTransactionPrediction(transaction);
        const id = getTransactionId(transaction);
        const amount = getTransactionAmount(transaction);
        const overall = getOverallResult(predictions);
        const risk = getRiskLevel(predictions);

        const date = transaction.created_at ||
            transaction.timestamp ||
            transaction.createdAt;

        const overallClass = overall === "Fraud"
            ? "fraud"
            : overall === "Legitimate"
                ? "legitimate"
                : "risk-unavailable";

        return `
            <tr>
                <td>${escapeHTML(id)}</td>
                <td>${escapeHTML(formatAmount(amount))}</td>
                <td>
                    <span class="${overallClass}">
                        ${escapeHTML(overall)}
                    </span>
                </td>
                <td>${modelCell(predictions, TRANSACTION_MODELS[0].keys)}</td>
                <td>${modelCell(predictions, TRANSACTION_MODELS[1].keys)}</td>
                <td>${modelCell(predictions, TRANSACTION_MODELS[2].keys)}</td>
                <td>${modelCell(predictions, TRANSACTION_MODELS[3].keys)}</td>
                <td>
                    <span class="risk-${risk.toLowerCase()}">
                        ${escapeHTML(risk)}
                    </span>
                </td>
                <td>${escapeHTML(formatDate(date))}</td>
                <td>
                    <button
                        type="button"
                        class="secondary-button"
                        data-investigate="${escapeHTML(id)}"
                    >
                        Investigate
                    </button>
                </td>
            </tr>
        `;
    }).join("");
}


function filterTransactions() {
    renderTransactionTable(getFilteredTransactions());
}

function renderTransactionDetails(transaction) {
    const panel = $("transactionDetails");
    const content = $("transactionDetailsContent");

    if (!panel || !content) return;

    const predictions = getTransactionPrediction(transaction);
    const id = getTransactionId(transaction);
    const amount = getTransactionAmount(transaction);
    const overall = getOverallResult(predictions);
    const risk = getRiskLevel(predictions);
    const probability = getFraudProbability(predictions);

    const outcomes = getAllModelOutcomes(predictions);
    const availableOutcomes = outcomes
        .map(item => item.outcome)
        .filter(Boolean);

    const fraudVotes = availableOutcomes.filter(
        item => item.fraud
    ).length;

    const legitimateVotes = availableOutcomes.filter(
        item => !item.fraud
    ).length;

    const unavailableVotes = 4 - availableOutcomes.length;

    let explanation = "";

    if (overall === "Fraud") {
        explanation = `${fraudVotes} out of 4 models predicted Fraud. The transaction is flagged for investigation.`;
    } else if (overall === "Legitimate") {
        explanation = `${legitimateVotes} out of 4 models predicted Legitimate. The majority decision is Legitimate.`;
    } else {
        explanation = `Only ${availableOutcomes.length} valid model predictions are available, or the models did not reach a 3-vote majority. Manual review is recommended.`;
    }

    const modelsHTML = outcomes.map(item => {
        const outcome = item.outcome;

        if (!outcome) {
            return `
                <div class="prediction-card">
                    <h4>${escapeHTML(item.name)}</h4>
                    <p class="risk-unavailable">Unavailable</p>
                    <p>No valid prediction available.</p>
                </div>
            `;
        }

        return `
            <div class="prediction-card">
                <h4>${escapeHTML(item.name)}</h4>
                <p class="${outcome.fraud ? "fraud" : "legitimate"}">
                    ${escapeHTML(outcome.label)}
                </p>
                <p>
                    Fraud probability:
                    ${
                        outcome.probability !== null
                            ? `${(outcome.probability * 100).toFixed(2)}%`
                            : "Not provided"
                    }
                </p>
            </div>
        `;
    }).join("");

    const overallClass = overall === "Fraud"
        ? "fraud"
        : overall === "Legitimate"
            ? "legitimate"
            : "risk-unavailable";

    content.innerHTML = `
        <div class="stats-grid">
            <div class="stat-card">
                <p>Transaction ID</p>
                <h2>${escapeHTML(id)}</h2>
            </div>

            <div class="stat-card">
                <p>Transaction Amount</p>
                <h2>${escapeHTML(formatAmount(amount))}</h2>
            </div>

            <div class="stat-card">
                <p>Overall Result</p>
                <h2 class="${overallClass}">
                    ${escapeHTML(overall)}
                </h2>
            </div>

            <div class="stat-card">
                <p>Risk Level</p>
                <h2>${escapeHTML(risk)}</h2>
            </div>
        </div>

        <div class="analysis-card">
            <h3>Model Agreement Summary</h3>

            <div class="stats-grid">
                <div class="stat-card">
                    <p>Fraud Votes</p>
                    <h2 class="fraud">${fraudVotes}/4</h2>
                </div>

                <div class="stat-card">
                    <p>Legitimate Votes</p>
                    <h2 class="legitimate">${legitimateVotes}/4</h2>
                </div>

                <div class="stat-card">
                    <p>Unavailable Models</p>
                    <h2>${unavailableVotes}/4</h2>
                </div>
            </div>

            <h3>Decision Explanation</h3>
            <p>${escapeHTML(explanation)}</p>
            <p>
                Decision rule: At least 3 out of 4 models must agree.
                Otherwise, the transaction is marked Needs Review.
            </p>
        </div>

        <div class="analysis-card">
            <h3>Model-wise Investigation</h3>
            <div class="models-grid">
                ${modelsHTML}
            </div>
        </div>

        <div class="analysis-card">
            <h3>Risk Assessment</h3>

            <p>
                Highest available RF/XGBoost fraud probability:
                <strong>
                    ${
                        probability === null
                            ? "Unavailable"
                            : `${(probability * 100).toFixed(2)}%`
                    }
                </strong>
            </p>

            <p>
                Risk level is calculated using the highest available
                Random Forest or XGBoost fraud probability.
            </p>

            <p>
                Created at:
                ${escapeHTML(formatDate(
                    transaction.created_at ||
                    transaction.timestamp ||
                    transaction.createdAt
                ))}
            </p>
        </div>
    `;

    panel.hidden = false;
    panel.scrollIntoView({
        behavior: "smooth",
        block: "start"
    });
}


function handleTransactionInvestigation(event) {
    const button = event.target.closest("[data-investigate]");
    if (!button) return;

    const id = button.dataset.investigate;
    const transaction = transactionData.find(
        item => getTransactionId(item) === id
    );

    if (transaction) {
        renderTransactionDetails(transaction);
    }
}

async function loadTransactions() {
    if (!authToken) return;

    try {
        const data = await apiRequest("/users/transactions");

        transactionData = getTransactionRows(data);

        filterTransactions();
    } catch (error) {
        console.error("Transaction history loading failed:", error);

        if ($("transactionTable")) {
            $("transactionTable").innerHTML = `
                <tr>
                    <td colspan="10">
                        Unable to load transactions:
                        ${escapeHTML(error.message)}
                    </td>
                </tr>
            `;
        }
    }
}

/* REPORTS */
function downloadFile(filename, content, mimeType) {
    const blob = new Blob([content], { type: mimeType });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = filename;
    document.body.appendChild(link);
    link.click();
    link.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
}

function reportRows() {
    return transactionData.map(transaction => ({
        transaction_id: transaction.transaction_id || transaction._id || transaction.id || "",
        predictions: getTransactionPrediction(transaction),
        created_at: transaction.created_at || transaction.timestamp || ""
    }));
}

function downloadReport(format) {
    clearMessage("reportMessage");
    const rows = reportRows();
    if (!rows.length) {
        showMessage("reportMessage", "No transaction data is available. Open Transactions and refresh first.");
        return;
    }

    if (format === "json") {
        downloadFile("QuantumSentinel_Report.json", JSON.stringify(rows, null, 2), "application/json");
    } else if (format === "csv") {
        const headers = ["transaction_id", "random_forest", "xgboost", "classical_rbm", "quantum_rbm", "created_at"];
        const csvCell = value => `"${String(value ?? "").replace(/"/g, '""')}"`;
        const lines = [headers.join(",")];

        rows.forEach(row => {
            const predictions = row.predictions || {};
            const getValue = keys => {
                for (const key of keys) {
                    const value = predictions[key];
                    if (value !== undefined && value !== null) {
                        return typeof value === "object" ? (value.result ?? value.prediction ?? value.label ?? "") : value;
                    }
                }
                return "";
            };
            lines.push([
                row.transaction_id,
                getValue(["random_forest", "Random Forest", "rf"]),
                getValue(["xgboost", "XGBoost", "xgb"]),
                getValue(["classical_rbm", "Classical RBM", "rbm"]),
                getValue(["quantum_rbm", "Quantum RBM", "quantum_assisted_rbm"]),
                row.created_at
            ].map(csvCell).join(","));
        });
        downloadFile("QuantumSentinel_Report.csv", lines.join("\n"), "text/csv;charset=utf-8");
    } else {
        showMessage("reportMessage", "Unsupported report format.");
        return;
    }

    showMessage("reportMessage", `${format.toUpperCase()} report downloaded.`, "success");
}

/* ADMIN */
async function loadAdminDashboard() {
    if (currentUser?.role?.toLowerCase() !== "admin") return;
    try {
        const data = await apiRequest("/admin/dashboard");
        const dashboard = data.dashboard || data;
        $("adminTotalUsers").textContent = findValue(dashboard, ["total_users", "users_count"]);
        $("adminTotalTransactions").textContent = findValue(dashboard, ["total_transactions", "transactions_count"]);
        $("adminTotalUploads").textContent = findValue(dashboard, ["total_uploads", "uploads_count"]);
        $("adminTotalAnalyses").textContent = findValue(dashboard, ["total_analyses", "analyses_count"]);
        clearMessage("adminMessage");
    } catch (error) {
        showMessage("adminMessage", error.message);
    }
}

async function loadAdminUsers() {
    if (currentUser?.role?.toLowerCase() !== "admin") return;
    try {
        const data = await apiRequest("/admin/users");
        const users = Array.isArray(data) ? data : (data.users || []);
        $("adminUsersTable").innerHTML = users.length ? users.map(user => `
            <tr>
                <td>${escapeHTML(user.full_name || "—")}</td>
                <td>${escapeHTML(user.email || "—")}</td>
                <td>${escapeHTML(user.role || "user")}</td>
                <td>${escapeHTML(user.is_active === false ? "Inactive" : "Active")}</td>
                <td>${escapeHTML(formatDate(user.created_at || user.createdAt))}</td>
            </tr>`).join("") : `<tr><td colspan="5">No users found.</td></tr>`;
    } catch (error) {
        $("adminUsersTable").innerHTML = `<tr><td colspan="5">${escapeHTML(error.message)}</td></tr>`;
    }
}

async function loadAdminActivity() {
    if (currentUser?.role?.toLowerCase() !== "admin") return;
    try {
        const data = await apiRequest("/admin/recent-activity");
        const activities = Array.isArray(data) ? data : (data.activities || data.recent_activity || []);
        $("adminActivityTable").innerHTML = activities.length ? activities.map(activity => `
            <tr>
                <td>${escapeHTML(activity.full_name || activity.user_name || activity.email || "—")}</td>
                <td>${escapeHTML(activity.email || activity.user_email || "—")}</td>
                <td>${escapeHTML(activity.ip_address || "—")}</td>
                <td>${escapeHTML(formatDate(activity.login_at || activity.created_at || activity.timestamp))}</td>
                <td>${escapeHTML(activity.status || activity.action || "—")}</td>
            </tr>`).join("") : `<tr><td colspan="5">No recent activity.</td></tr>`;
    } catch (error) {
        $("adminActivityTable").innerHTML = `<tr><td colspan="5">${escapeHTML(error.message)}</td></tr>`;
    }
}

/* EVENT LISTENERS */

/* EVENT LISTENERS */
function setupEventListeners() {

    // 1. Navigation
    setupNavigation();

    // 2. Authentication
    $("loginForm")?.addEventListener("submit", handleLogin);
    $("registerForm")?.addEventListener("submit", handleRegister);
    // Show / Hide Password
document.querySelectorAll(".toggle-password").forEach(button => {
    button.addEventListener("click", () => {
        const input = $(button.dataset.target);

        if (!input) return;

        const isPassword = input.type === "password";

        input.type = isPassword ? "text" : "password";
        button.textContent = isPassword ? "Hide" : "Show";
    });
});
    document.addEventListener("click", event => {
        const registerLink = event.target.closest("#showRegister");
        const loginLink = event.target.closest("#showLogin");

        if (registerLink) {
            event.preventDefault();
            showRegisterPanel();
            return;
        }

        if (loginLink) {
            event.preventDefault();
            showLoginPanel();
        }
    });

    // 3. Main application
    $("logoutButton")?.addEventListener("click", logout);
    $("predictionForm")?.addEventListener("submit", handlePrediction);

    // 4. Transaction investigation
    $("refreshTransactions")?.addEventListener("click", loadTransactions);
    $("transactionSearch")?.addEventListener("input", filterTransactions);
    $("transactionFilter")?.addEventListener("change", filterTransactions);
    $("transactionSort")?.addEventListener("change", filterTransactions);
    $("transactionTable")?.addEventListener(
        "click",
        handleTransactionInvestigation
    );

    $("closeTransactionDetails")?.addEventListener("click", () => {
        const panel = $("transactionDetails");
        if (panel) panel.hidden = true;
    });

    // 5. Upload handlers (only if implemented)
    if (typeof handleUpload === "function") {
        $("uploadForm")?.addEventListener("submit", handleUpload);
    }

    if (typeof handleFileSelection === "function") {
        $("transactionFile")?.addEventListener("change", handleFileSelection);
    }

    if (typeof handleBatchAnalysis === "function") {
        $("analyzeBatchButton")?.addEventListener("click", handleBatchAnalysis);
    }

    // 6. Admin
    $("refreshUsersButton")?.addEventListener("click", loadAdminUsers);
    $("refreshActivityButton")?.addEventListener("click", loadAdminActivity);

    // 7. Reports
    document.querySelectorAll("[data-format]").forEach(button => {
        button.addEventListener("click", () => {
            downloadReport(button.dataset.format);
        });
    });
}


/* STARTUP */
async function initializeApp() {
    setupEventListeners();
    createFeatureInputs();

    if ($("currentDate")) {
        $("currentDate").textContent = new Date().toLocaleDateString(undefined, {
            weekday: "short", year: "numeric", month: "short", day: "numeric"
        });
    }

    if (!authToken || !currentUser) {
        showAuthScreen();
        showLoginPanel();
        return;
    }

    try {
        const profile = await apiRequest("/users/me");
        currentUser = profile.user || profile;
        localStorage.setItem(STORAGE_USER, JSON.stringify(currentUser));
        showAppScreen();
    } catch (error) {
        console.warn("Saved session could not be restored:", error);
        logout();
    }
}

if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initializeApp, { once: true });
} else {
    initializeApp();
}
[
  "authContainer",
  "appContainer",
  "loginPanel",
  "registerPanel"
].forEach(id => {
  const el = document.getElementById(id);
  console.log(id, el ? {
    hidden: el.hidden,
    className: el.className,
    display: getComputedStyle(el).display
  } : "NOT FOUND");
});
