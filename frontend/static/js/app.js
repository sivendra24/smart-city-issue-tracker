const token = localStorage.getItem("token");
const user = JSON.parse(localStorage.getItem("user") || "null");
let statusChart = null;

function showMessage(text, type = "success") {
    const box = document.getElementById("message");
    if (box) {
        box.innerHTML = `<div class="alert alert-${type}">${text}</div>`;
        box.scrollIntoView({behavior: "smooth", block: "nearest"});
    }

    const toastBox = document.getElementById("toastBox");
    if (toastBox) {
        const toast = document.createElement("div");
        toast.className = `toast-message toast-${type}`;
        toast.innerText = text;
        toastBox.appendChild(toast);

        setTimeout(function () {
            toast.remove();
        }, 3500);
    }
}

function authHeaders() {
    return {
        "Content-Type": "application/json",
        "Authorization": "Bearer " + token
    };
}

function statusBadge(status) {
    return `<span class="badge badge-${status}">${status.replace("_", " ")}</span>`;
}

function checkLogin(role) {
    if (!token || !user) {
        window.location.href = "/login";
        return;
    }

    if (role && user.role !== role) {
        window.location.href = "/" + user.role + "/dashboard";
    }
}

const logoutBtn = document.getElementById("logoutBtn");
if (logoutBtn && token) {
    logoutBtn.classList.remove("d-none");
    document.getElementById("loginLink").classList.add("d-none");
    document.getElementById("registerLink").classList.add("d-none");
    logoutBtn.onclick = function () {
        localStorage.clear();
        window.location.href = "/login";
    };
}

const loginForm = document.getElementById("loginForm");
if (loginForm) {
    loginForm.onsubmit = async function (event) {
        event.preventDefault();

        const response = await fetch("/api/login", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({
                email: document.getElementById("email").value,
                password: document.getElementById("password").value
            })
        });

        const result = await response.json();

        if (!result.success) {
            showMessage(result.message, "danger");
            return;
        }

        localStorage.setItem("token", result.access_token);
        localStorage.setItem("user", JSON.stringify(result.user));
        window.location.href = "/" + result.user.role + "/dashboard";
    };
}

const registerForm = document.getElementById("registerForm");
if (registerForm) {
    registerForm.onsubmit = async function (event) {
        event.preventDefault();

        const response = await fetch("/api/register", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({
                full_name: document.getElementById("full_name").value,
                email: document.getElementById("email").value,
                phone: document.getElementById("phone").value,
                role: document.getElementById("role").value,
                password: document.getElementById("password").value
            })
        });

        const result = await response.json();

        if (!result.success) {
            showMessage(result.message, "danger");
            return;
        }

        showMessage("User registered successfully. Please login.");
        registerForm.reset();
    };
}

async function loadCitizenDashboard() {
    checkLogin("citizen");

    const response = await fetch("/api/issues", {headers: authHeaders()});
    const result = await response.json();
    const table = document.getElementById("citizenIssues");

    table.innerHTML = "";

    if (!result.data || result.data.length === 0) {
        table.innerHTML = `<tr><td colspan="5" class="text-center muted-text py-4">No issues reported yet.</td></tr>`;
        return;
    }

    result.data.forEach(function (issue) {
        let feedbackButton = "-";
        if (issue.feedback_given) {
            feedbackButton = `<span class="soft-pill"><i class="bi bi-check2-circle"></i> Recorded</span>`;
        } else if (issue.status === "resolved" || issue.status === "closed") {
            feedbackButton = `<button class="btn btn-sm btn-primary" onclick="openFeedback(${issue.id})">Feedback</button>`;
        }

        table.innerHTML += `
            <tr>
                <td>${issue.issue_code}</td>
                <td>${issue.title}</td>
                <td>${issue.priority}</td>
                <td>${statusBadge(issue.status)}</td>
                <td>${feedbackButton}</td>
            </tr>
        `;
    });
}

const issueForm = document.getElementById("issueForm");
if (issueForm) {
    loadCitizenDashboard();

    issueForm.onsubmit = async function (event) {
        event.preventDefault();

        const formData = new FormData();
        formData.append("title", document.getElementById("title").value);
        formData.append("description", document.getElementById("description").value);
        formData.append("category", document.getElementById("category").value);
        formData.append("priority", document.getElementById("priority").value);
        formData.append("location", document.getElementById("location").value);

        const image = document.getElementById("image").files[0];
        if (image) {
            formData.append("image", image);
        }

        const response = await fetch("/api/issues", {
            method: "POST",
            headers: {"Authorization": "Bearer " + token},
            body: formData
        });

        const result = await response.json();

        if (!result.success) {
            showMessage(result.message, "danger");
            return;
        }

        showMessage("Issue reported successfully.");
        issueForm.reset();
        loadCitizenDashboard();
    };
}

function openFeedback(issueId) {
    document.getElementById("feedbackIssueId").value = issueId;
    document.getElementById("feedbackRating").value = "";
    document.getElementById("feedbackComment").value = "";
    const modal = new bootstrap.Modal(document.getElementById("feedbackModal"));
    modal.show();
}

const feedbackForm = document.getElementById("feedbackForm");
if (feedbackForm) {
    feedbackForm.onsubmit = async function (event) {
        event.preventDefault();

        const issueId = document.getElementById("feedbackIssueId").value;
        const rating = document.getElementById("feedbackRating").value;
        const comment = document.getElementById("feedbackComment").value;

        const response = await fetch("/api/feedback/" + issueId, {
            method: "POST",
            headers: authHeaders(),
            body: JSON.stringify({rating: rating, comment: comment})
        });

        const result = await response.json();
        showMessage(result.message, result.success ? "success" : "danger");

        if (result.success) {
            bootstrap.Modal.getInstance(document.getElementById("feedbackModal")).hide();
            feedbackForm.reset();
            loadCitizenDashboard();
        }
    };
}

async function loadAdminDashboard() {
    checkLogin("admin");

    const issuesResponse = await fetch("/api/issues", {headers: authHeaders()});
    const workersResponse = await fetch("/api/workers", {headers: authHeaders()});
    const analyticsResponse = await fetch("/api/analytics", {headers: authHeaders()});

    const issues = await issuesResponse.json();
    const workers = await workersResponse.json();
    const analytics = await analyticsResponse.json();

    const cards = document.getElementById("analyticsCards");
    const data = analytics.data;

    cards.innerHTML = `
        <div class="col-md-3"><div class="box"><span class="soft-pill"><i class="bi bi-grid"></i> Total</span><h4 class="mt-3">${data.total_issues}</h4><p class="muted-text mb-0">Total Issues</p></div></div>
        <div class="col-md-3"><div class="box"><span class="soft-pill"><i class="bi bi-folder2-open"></i> Open</span><h4 class="mt-3">${data.open_issues}</h4><p class="muted-text mb-0">Open Issues</p></div></div>
        <div class="col-md-3"><div class="box"><span class="soft-pill"><i class="bi bi-hourglass-split"></i> Active</span><h4 class="mt-3">${data.in_progress_issues}</h4><p class="muted-text mb-0">In Progress</p></div></div>
        <div class="col-md-3"><div class="box"><span class="soft-pill"><i class="bi bi-check2-circle"></i> Done</span><h4 class="mt-3">${data.resolved_issues}</h4><p class="muted-text mb-0">Resolved</p></div></div>
    `;

    const workerOptions = workers.data.map(function (worker) {
        return `<option value="${worker.id}">${worker.full_name}</option>`;
    }).join("");

    const table = document.getElementById("adminIssues");
    table.innerHTML = "";

    if (!issues.data || issues.data.length === 0) {
        table.innerHTML = `<tr><td colspan="6" class="text-center muted-text py-4">No issues available.</td></tr>`;
    }

    issues.data.forEach(function (issue) {
        table.innerHTML += `
            <tr>
                <td>${issue.issue_code}</td>
                <td>${issue.title}</td>
                <td>${issue.category}</td>
                <td>${statusBadge(issue.status)}</td>
                <td>${issue.worker_name || "-"}</td>
                <td>
                    <select class="form-select form-select-sm" onchange="assignIssue(${issue.id}, this.value)">
                        <option value="">Select worker</option>
                        ${workerOptions}
                    </select>
                </td>
            </tr>
        `;
    });

    if (statusChart) {
        statusChart.destroy();
    }

    statusChart = new Chart(document.getElementById("statusChart"), {
        type: "bar",
        data: {
            labels: ["Open", "In Progress", "Resolved", "Closed"],
            datasets: [{
                label: "Issues",
                data: [data.open_issues, data.in_progress_issues, data.resolved_issues, data.closed_issues],
                backgroundColor: ["#60a5fa", "#fbbf24", "#34d399", "#9ca3af"]
            }]
        }
    });
}

async function assignIssue(issueId, workerId) {
    if (!workerId) {
        return;
    }

    const response = await fetch("/api/issues/" + issueId + "/assign", {
        method: "PATCH",
        headers: authHeaders(),
        body: JSON.stringify({worker_id: workerId})
    });

    const result = await response.json();
    showMessage(result.message, result.success ? "success" : "danger");
    loadAdminDashboard();
}

if (document.getElementById("adminIssues")) {
    loadAdminDashboard();
}

async function loadWorkerDashboard() {
    checkLogin("worker");

    const response = await fetch("/api/issues", {headers: authHeaders()});
    const result = await response.json();
    const table = document.getElementById("workerIssues");

    table.innerHTML = "";

    if (!result.data || result.data.length === 0) {
        table.innerHTML = `<tr><td colspan="6" class="text-center muted-text py-4">No assigned issues yet.</td></tr>`;
        return;
    }

    result.data.forEach(function (issue) {
        table.innerHTML += `
            <tr>
                <td>${issue.issue_code}</td>
                <td>${issue.title}</td>
                <td>${issue.location}</td>
                <td>${issue.priority}</td>
                <td>${statusBadge(issue.status)}</td>
                <td>
                    <select class="form-select form-select-sm" onchange="updateIssueStatus(${issue.id}, this.value)">
                        <option value="">Change status</option>
                        <option value="in_progress">In Progress</option>
                        <option value="resolved">Resolved</option>
                        <option value="closed">Closed</option>
                    </select>
                </td>
            </tr>
        `;
    });
}

async function updateIssueStatus(issueId, status) {
    if (!status) {
        return;
    }

    const response = await fetch("/api/issues/" + issueId + "/status", {
        method: "PATCH",
        headers: authHeaders(),
        body: JSON.stringify({status: status})
    });

    const result = await response.json();
    showMessage(result.message, result.success ? "success" : "danger");
    loadWorkerDashboard();
}

if (document.getElementById("workerIssues")) {
    loadWorkerDashboard();
}
