/**
 * Freight Invoice Audit Agent - Frontend
 * Integrates with FastAPI backend at /audit, /dashboard, /history, /download-report
 */

// const API_BASE = "http://127.0.0.1:8000";
const API_BASE = "";

const files = {
    contract: null,
    invoice: null,
    shipment: null,
};

let currentInvoiceNumber = null;

const LOADING_MESSAGES = [
    "Uploading documents...",
    "Parsing PDF files...",
    "Extracting contract data with AI...",
    "Extracting invoice & shipment data...",
    "Building contract knowledge base...",
    "Running 9 audit validation rules...",
    "Generating AI explanations...",
    "Creating PDF audit report...",
];

// ─── Utilities ───────────────────────────────────────────────────────────────

function formatValue(value) {
    if (value === null || value === undefined || value === "") return "—";
    if (typeof value === "number") {
        return Number.isInteger(value) ? value.toString() : value.toFixed(2);
    }
    return String(value);
}

function formatFileSize(bytes) {
    if (bytes < 1024) return `${bytes} B`;
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
    return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

function showToast(title, text, type = "success") {
    const container = document.getElementById("toast-container");
    const toast = document.createElement("div");
    toast.className = `toast toast-${type}`;

    const iconPath = type === "error"
        ? "M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm1 15h-2v-2h2v2zm0-4h-2V7h2v6z"
        : "M9 16.17L4.83 12l-1.42 1.41L9 19 21 7l-1.41-1.41z";

    toast.innerHTML = `
        <svg class="toast-icon" viewBox="0 0 24 24" fill="currentColor"><path d="${iconPath}"/></svg>
        <div class="toast-body">
            <div class="toast-title">${title}</div>
            <div class="toast-text">${text}</div>
        </div>
        <button class="toast-close" aria-label="Close">&times;</button>
    `;

    container.appendChild(toast);
    requestAnimationFrame(() => toast.classList.add("show"));

    const remove = () => {
        toast.classList.remove("show");
        setTimeout(() => toast.remove(), 300);
    };

    toast.querySelector(".toast-close").addEventListener("click", remove);
    setTimeout(remove, 5000);
}

function setLoading(active, messageIndex = 0) {
    const overlay = document.getElementById("loading-overlay");
    const msg = document.getElementById("loading-msg");

    if (active) {
        overlay.classList.add("active");
        msg.textContent = LOADING_MESSAGES[messageIndex] || LOADING_MESSAGES[0];
    } else {
        overlay.classList.remove("active");
    }
}

let loadingInterval = null;

function startLoadingAnimation() {
    let index = 0;
    setLoading(true, 0);
    loadingInterval = setInterval(() => {
        index = (index + 1) % LOADING_MESSAGES.length;
        document.getElementById("loading-msg").textContent = LOADING_MESSAGES[index];
    }, 4000);
}

function stopLoadingAnimation() {
    if (loadingInterval) {
        clearInterval(loadingInterval);
        loadingInterval = null;
    }
    setLoading(false);
}

// ─── API Calls ───────────────────────────────────────────────────────────────

async function apiFetch(path, options = {}) {
    const response = await fetch(`${API_BASE}${path}`, options);

    if (!response.ok) {
        let detail = `Request failed (${response.status})`;
        try {
            const err = await response.json();
            detail = err.detail || err.message || detail;
        } catch {
            // ignore parse errors
        }
        throw new Error(detail);
    }

    const contentType = response.headers.get("content-type") || "";
    if (contentType.includes("application/json")) {
        return response.json();
    }
    return response;
}

async function loadDashboard() {
    try {
        const data = await apiFetch("/dashboard");
        document.getElementById("stat-invoices").textContent = data.total_invoices;
        document.getElementById("stat-audits").textContent = data.total_audits;
        document.getElementById("stat-passed").textContent = data.passed;
        document.getElementById("stat-failed").textContent = data.failed;

        const passRate = data.pass_percentage || 0;
        document.getElementById("pass-rate").textContent = `${passRate}%`;
        document.getElementById("pass-rate-bar").style.width = `${passRate}%`;
    } catch (err) {
        console.error("Dashboard load failed:", err);
        document.querySelector(".header-badge").innerHTML = `
            <span style="background-color:#ef4444;box-shadow:0 0 8px #ef4444"></span>
            Backend Offline
        `;
    }
}

async function loadHistory() {
    const container = document.getElementById("history-list");

    try {
        const data = await apiFetch("/history");

        if (!Array.isArray(data)) {
            container.innerHTML = `<p class="history-empty">${data.message || "No audit history found."}</p>`;
            return;
        }

        const grouped = {};
        for (const row of data) {
            const inv = row.invoice_number;
            if (!grouped[inv]) {
                grouped[inv] = { passed: 0, failed: 0, skipped: 0, rules: [] };
            }
            grouped[inv].rules.push(row);
            const status = (row.status || "").toUpperCase();
            if (status === "PASSED") grouped[inv].passed++;
            else if (status === "FAILED") grouped[inv].failed++;
            else grouped[inv].skipped++;
        }

        const invoices = Object.keys(grouped).sort().reverse();

        if (invoices.length === 0) {
            container.innerHTML = `<p class="history-empty">No audit history found.</p>`;
            return;
        }

        container.innerHTML = invoices.map((inv) => {
            const g = grouped[inv];
            const total = g.passed + g.failed + g.skipped;
            const statusClass = g.failed > 0 ? "history-status-failed" : "history-status-passed";
            const statusLabel = g.failed > 0 ? "Has Failures" : "All Passed";

            return `
                <div class="history-item" data-invoice="${inv}">
                    <div class="history-item-header">
                        <div class="history-item-info">
                            <span class="history-invoice">${inv}</span>
                            <span class="history-meta">${total} rules checked</span>
                        </div>
                        <div class="history-item-actions">
                            <span class="history-badge ${statusClass}">${statusLabel}</span>
                            <span class="history-counts">
                                <span class="count-passed">${g.passed} passed</span>
                                <span class="count-failed">${g.failed} failed</span>
                                <span class="count-skipped">${g.skipped} skipped</span>
                            </span>
                            <button class="btn btn-secondary btn-sm history-view-btn" data-invoice="${inv}">View</button>
                            <button class="btn btn-secondary btn-sm history-download-btn" data-invoice="${inv}">PDF</button>
                        </div>
                    </div>
                    <div class="history-item-body" id="history-body-${inv}"></div>
                </div>
            `;
        }).join("");

        container.querySelectorAll(".history-view-btn").forEach((btn) => {
            btn.addEventListener("click", () => viewInvoiceHistory(btn.dataset.invoice));
        });

        container.querySelectorAll(".history-download-btn").forEach((btn) => {
            btn.addEventListener("click", () => downloadReport(btn.dataset.invoice));
        });
    } catch (err) {
        container.innerHTML = `<p class="history-empty">Failed to load history: ${err.message}</p>`;
    }
}

async function viewInvoiceHistory(invoiceNumber) {
    const body = document.getElementById(`history-body-${invoiceNumber}`);
    if (!body) return;

    if (body.classList.contains("open")) {
        body.classList.remove("open");
        body.innerHTML = "";
        return;
    }

    try {
        const data = await apiFetch(`/history/${encodeURIComponent(invoiceNumber)}`);
        const rows = Array.isArray(data) ? data : [];

        body.innerHTML = rows.map((row) => {
            const status = (row.status || "SKIPPED").toUpperCase();
            const badgeClass = status === "PASSED" ? "badge-passed"
                : status === "FAILED" ? "badge-failed" : "badge-skipped";

            return `
                <div class="history-rule-row">
                    <span class="badge ${badgeClass}">${status}</span>
                    <span class="history-rule-name">${row.rule}</span>
                    <span class="history-rule-msg">${row.message || ""}</span>
                </div>
            `;
        }).join("");

        body.classList.add("open");
    } catch (err) {
        showToast("History Error", err.message, "error");
    }
}

async function runAudit() {
    if (!files.contract || !files.invoice || !files.shipment) {
        showToast("Missing Files", "Please upload all three PDF documents.", "error");
        return;
    }

    const formData = new FormData();
    formData.append("contract", files.contract);
    formData.append("invoice", files.invoice);
    formData.append("shipment", files.shipment);

    const btn = document.getElementById("audit-btn");
    btn.disabled = true;
    startLoadingAnimation();

    try {
        const data = await apiFetch("/audit", { method: "POST", body: formData });

         console.log(data); /////

        if (!data.success) {
            throw new Error(data.error || data.message || "Audit failed");
        }

        currentInvoiceNumber = data.invoice?.invoice_number || null;
        renderResults(data);
        showToast("Audit Complete", data.message, "success");

        await loadDashboard();
        await loadHistory();
    } catch (err) {
        showToast("Audit Failed", err.message, "error");
    } finally {
        stopLoadingAnimation();
        btn.disabled = false;
        updateAuditButton();
    }
}

function downloadReport(invoiceNumber) {
    if (!invoiceNumber) return;
    window.open(`${API_BASE}/download-report/${encodeURIComponent(invoiceNumber)}`, "_blank");
}

// ─── Rendering ───────────────────────────────────────────────────────────────

function renderInfoTable(title, data, fields) {
    const rows = fields.map(([label, key]) => `
        <tr>
            <td class="info-label">${label}</td>
            <td class="info-value">${formatValue(data[key])}</td>
        </tr>
    `).join("");

    return `
        <div class="card" style="margin-bottom:0;padding:1.25rem;">
            <h3 class="card-title" style="font-size:1rem;">${title}</h3>
            <table class="info-table">${rows}</table>
        </div>
    `;
}

function renderResults(data) {
    const results = data.audit_results || [];
    const passed = results.filter((r) => r.status === "PASSED").length;
    const failed = results.filter((r) => r.status === "FAILED").length;
    const skipped = results.filter((r) => r.status === "SKIPPED").length;
    const total = results.length;
    const passRate = total ? Math.round((passed / total) * 100) : 0;

    document.getElementById("audit-summary").innerHTML = `
        <div class="summary-card summary-total">
            <div class="summary-icon">
                <svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor"><path d="M19 3H5c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h14c1.1 0 2-.9 2-2V5c0-1.1-.9-2-2-2z"/></svg>
            </div>
            <div class="summary-info">
                <span class="summary-val">${total}</span>
                <span class="summary-lbl">Rules Checked</span>
            </div>
        </div>
        <div class="summary-card summary-passed">
            <div class="summary-icon">
                <svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor"><path d="M9 16.17L4.83 12l-1.42 1.41L9 19 21 7l-1.41-1.41z"/></svg>
            </div>
            <div class="summary-info">
                <span class="summary-val">${passed}</span>
                <span class="summary-lbl">Passed</span>
            </div>
        </div>
        <div class="summary-card summary-failed">
            <div class="summary-icon">
                <svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor"><path d="M19 6.41L17.59 5 12 10.59 6.41 5 5 6.41 10.59 12 5 17.59 6.41 19 12 13.41 17.59 19 19 17.59 13.41 12z"/></svg>
            </div>
            <div class="summary-info">
                <span class="summary-val">${failed}</span>
                <span class="summary-lbl">Failed</span>
            </div>
        </div>
        <div class="summary-card summary-skipped">
            <div class="summary-icon">
                <svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor"><path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm1 15h-2v-6h2v6zm0-8h-2V7h2v2z"/></svg>
            </div>
            <div class="summary-info">
                <span class="summary-val">${skipped}</span>
                <span class="summary-lbl">Skipped</span>
            </div>
        </div>
    `;

    const contractFields = [
        ["Contract ID", "contract_id"], ["Carrier", "carrier_name"],
        ["Origin", "origin"], ["Destination", "destination"],
        ["Rate per KG", "rate_per_kg"], ["Fuel Surcharge", "fuel_surcharge"],
        ["GST", "gst"], ["Payment Terms", "payment_terms"],
    ];
    const invoiceFields = [
        ["Invoice Number", "invoice_number"], ["Invoice Date", "invoice_date"],
        ["Carrier", "carrier_name"], ["Shipment ID", "shipment_id"],
        ["Weight", "shipment_weight"], ["Transport Charge", "transportation_charge"],
        ["Fuel Surcharge", "fuel_surcharge"], ["GST", "gst"],
        ["Total Amount", "total_amount"],
    ];
    const shipmentFields = [
        ["Shipment ID", "shipment_id"], ["Carrier", "carrier_name"],
        ["Origin", "origin"], ["Destination", "destination"],
        ["Dispatch Date", "dispatch_date"], ["Delivery Date", "delivery_date"],
        ["Actual Weight", "actual_weight"], ["Status", "status"],
    ];

    document.getElementById("extracted-info").innerHTML = [
        renderInfoTable("Contract", data.contract || {}, contractFields),
        renderInfoTable("Invoice", data.invoice || {}, invoiceFields),
        renderInfoTable("Shipment", data.shipment || {}, shipmentFields),
    ].join("");

    document.getElementById("rule-results").innerHTML = results.map((rule, i) => {
        const status = (rule.status || "SKIPPED").toUpperCase();
        const statusLower = status.toLowerCase();
        const badgeClass = status === "PASSED" ? "badge-passed"
            : status === "FAILED" ? "badge-failed" : "badge-skipped";

        return `
            <div class="rule-card ${statusLower}" data-index="${i}">
                <div class="rule-header" role="button" tabindex="0" aria-expanded="false">
                    <div class="rule-header-left">
                        <span class="rule-name">${rule.rule}</span>
                        <span class="badge ${badgeClass}">${status}</span>
                    </div>
                    <svg class="rule-arrow" viewBox="0 0 24 24" fill="currentColor"><path d="M7.41 8.59L12 13.17l4.59-4.58L18 10l-6 6-6-6 1.41-1.41z"/></svg>
                </div>
                <div class="rule-body">
                    <div class="rule-body-inner">
                        <div class="rule-content">
                            <div class="rule-message">${rule.message || rule.reason || "No message"}</div>
                            <div class="comparison-grid">
                                <div class="comparison-item">
                                    <div class="comparison-lbl">Expected</div>
                                    <div class="comparison-val">${formatValue(rule.expected)}</div>
                                </div>
                                <div class="comparison-item">
                                    <div class="comparison-lbl">Actual</div>
                                    <div class="comparison-val">${formatValue(rule.actual)}</div>
                                </div>
                                <div class="comparison-item diff">
                                    <div class="comparison-lbl">Difference</div>
                                    <div class="comparison-val">${formatValue(rule.difference)}</div>
                                </div>
                            </div>
                            ${rule.ai_explanation ? `
                                <div class="ai-explanation-box">
                                    <div class="ai-explanation-title">
                                        <svg viewBox="0 0 24 24"><path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-1 17.93c-3.95-.49-7-3.85-7-7.93 0-.62.08-1.21.21-1.79L9 15v1c0 1.1.9 2 2 2v1.93zm6.9-2.54c-.26-.81-1-1.39-1.9-1.39h-1v-3c0-.55-.45-1-1-1H8v-2h2c.55 0 1-.45 1-1V7h2c1.1 0 2-.9 2-2v-.41c2.93 1.19 5 4.06 5 7.41 0 2.08-.8 3.97-2.1 5.39z"/></svg>
                                        AI Explanation
                                    </div>
                                    <p class="ai-explanation-text">${rule.ai_explanation}</p>
                                </div>
                            ` : ""}
                        </div>
                    </div>
                </div>
            </div>
        `;
    }).join("");

    bindRuleCards();

    const invNum = data.invoice?.invoice_number || "invoice";
    document.getElementById("report-filename").textContent =
        `Report saved as ${invNum}_audit_report.pdf`;

    document.getElementById("results-section").classList.add("active");
    document.getElementById("results-section").scrollIntoView({ behavior: "smooth", block: "start" });
}

function bindRuleCards() {
    document.querySelectorAll(".rule-card .rule-header").forEach((header) => {
        const toggle = () => {
            const card = header.closest(".rule-card");
            const isOpen = card.classList.toggle("open");
            header.setAttribute("aria-expanded", isOpen);
        };
        header.addEventListener("click", toggle);
        header.addEventListener("keydown", (e) => {
            if (e.key === "Enter" || e.key === " ") {
                e.preventDefault();
                toggle();
            }
        });
    });
}

function setAllRules(open) {
    document.querySelectorAll(".rule-card").forEach((card) => {
        card.classList.toggle("open", open);
        const header = card.querySelector(".rule-header");
        if (header) header.setAttribute("aria-expanded", open);
    });
}

// ─── File Upload Handling ────────────────────────────────────────────────────

function updateAuditButton() {
    const ready = files.contract && files.invoice && files.shipment;
    document.getElementById("audit-btn").disabled = !ready;
}

function handleFileSelect(field, file) {
    if (!file) return;

    if (file.type !== "application/pdf" && !file.name.toLowerCase().endsWith(".pdf")) {
        showToast("Invalid File", "Please upload a PDF file.", "error");
        return;
    }

    files[field] = file;

    const box = document.getElementById(`upload-${field}`);
    const status = document.getElementById(`status-${field}`);
    const details = document.getElementById(`details-${field}`);

    box.classList.add("has-file");
    status.innerHTML = `
        <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor"><path d="M9 16.17L4.83 12l-1.42 1.41L9 19 21 7l-1.41-1.41z"/></svg>
        ${file.name}
    `;
    details.textContent = formatFileSize(file.size);

    updateAuditButton();
}

function initUploadBoxes() {
    document.querySelectorAll(".upload-box").forEach((box) => {
        const field = box.dataset.type;
        const input = box.querySelector('input[type="file"]');

        input.addEventListener("change", (e) => {
            const file = e.target.files[0];
            if (file) handleFileSelect(field, file);
        });

        box.addEventListener("dragover", (e) => {
            e.preventDefault();
            box.classList.add("dragover");
        });

        box.addEventListener("dragleave", () => {
            box.classList.remove("dragover");
        });

        box.addEventListener("drop", (e) => {
            e.preventDefault();
            box.classList.remove("dragover");
            const file = e.dataTransfer.files[0];
            if (file) handleFileSelect(field, file);
        });
    });
}

// ─── Init ────────────────────────────────────────────────────────────────────

document.addEventListener("DOMContentLoaded", () => {
    initUploadBoxes();

    document.getElementById("audit-btn").addEventListener("click", runAudit);
    document.getElementById("download-report-btn").addEventListener("click", () => {
        downloadReport(currentInvoiceNumber);
    });
    document.getElementById("expand-all-btn").addEventListener("click", () => setAllRules(true));
    document.getElementById("collapse-all-btn").addEventListener("click", () => setAllRules(false));
    document.getElementById("refresh-history-btn").addEventListener("click", loadHistory);

    loadDashboard();
    loadHistory();
});
