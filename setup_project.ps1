# ============================================================
# JOB RECRUITMENT MANAGEMENT SYSTEM
# AUTOMATIC PROJECT SETUP
# Clean and Updated Version
# ============================================================

$ErrorActionPreference = "Stop"

# ------------------------------------------------------------
# 1. PROJECT LOCATION
# ------------------------------------------------------------

$ProjectPath = $PSScriptRoot

if ([string]::IsNullOrWhiteSpace($ProjectPath)) {
    throw "Please save this script inside the project folder first."
}

Set-Location $ProjectPath

Write-Host ""
Write-Host "============================================" -ForegroundColor Cyan
Write-Host " JOB RECRUITMENT SYSTEM - PROJECT SETUP" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan

# ------------------------------------------------------------
# 2. BACKUP EXISTING PROJECT
# ------------------------------------------------------------

$BackupName = "backup_before_setup_$(Get-Date -Format 'yyyyMMdd_HHmmss')"
$BackupPath = Join-Path $ProjectPath $BackupName

New-Item -ItemType Directory -Path $BackupPath -Force | Out-Null

$FilesToBackup = @(
    "app.py",
    "config.py",
    "requirements.txt",
    "templates",
    "static"
)

foreach ($Item in $FilesToBackup) {

    $Source = Join-Path $ProjectPath $Item
    $Destination = Join-Path $BackupPath $Item

    if (Test-Path $Source) {

        Copy-Item -Path $Source -Destination $Destination -Recurse -Force

        Write-Host "Backup completed: $Item" -ForegroundColor Green
    }
}

Write-Host "Backup location: $BackupName" -ForegroundColor Yellow

# ------------------------------------------------------------
# 3. CREATE REQUIRED FOLDERS
# ------------------------------------------------------------

$Directories = @(
    "templates",
    "static",
    "static/css",
    "static/js"
)

foreach ($Directory in $Directories) {

    $FullPath = Join-Path $ProjectPath $Directory

    New-Item -ItemType Directory -Path $FullPath -Force | Out-Null

    Write-Host "Folder ready: $Directory" -ForegroundColor Green
}

# ------------------------------------------------------------
# 4. FILE WRITING FUNCTION
# ------------------------------------------------------------

function Write-ProjectFile {

    param (
        [Parameter(Mandatory = $true)]
        [string]$FilePath,

        [Parameter(Mandatory = $true)]
        [string]$Content
    )

    $FullPath = Join-Path $ProjectPath $FilePath
    $ParentDirectory = Split-Path $FullPath -Parent

    if (!(Test-Path $ParentDirectory)) {
        New-Item -ItemType Directory -Path $ParentDirectory -Force |
            Out-Null
    }

    Set-Content -Path $FullPath -Value $Content -Encoding UTF8

    Write-Host "Updated: $FilePath" -ForegroundColor Green
}

# ============================================================
# PART 2: LOGIN AND SIGNUP PAGES
# ============================================================

Write-ProjectFile -FilePath "templates/login.html" -Content @'
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Login | JobPortal</title>
    <link rel="stylesheet" href="{{ url_for('static', filename='css/style.css') }}">
</head>
<body class="auth-page">

    <main class="auth-card">
        <h1>JobPortal</h1>
        <p class="auth-subtitle">Login to your account</p>

        {% if login_message %}
            <div class="alert alert-error">{{ login_message }}</div>
        {% endif %}

        {% with messages = get_flashed_messages(with_categories=true) %}
            {% for category, message in messages %}
                <div class="alert alert-{{ category }}">{{ message }}</div>
            {% endfor %}
        {% endwith %}

        <form method="POST" action="{{ url_for('login') }}">

            <div class="form-group">
                <label for="email">Email Address</label>
                <input
                    type="email"
                    id="email"
                    name="email"
                    autocomplete="email"
                    required
                >
            </div>

            <div class="form-group">
                <label for="password">Password</label>
                <input
                    type="password"
                    id="password"
                    name="password"
                    autocomplete="current-password"
                    required
                >
            </div>

            <button type="submit" class="btn btn-primary btn-full">
                Login
            </button>
        </form>

        <p class="auth-footer">
            Don't have an account?
            <a href="{{ url_for('signup') }}">Create Account</a>
        </p>

        <p class="auth-footer">
            <a href="{{ url_for('jobs') }}">Browse Jobs</a>
        </p>
    </main>

</body>
</html>
'@

Write-ProjectFile -FilePath "templates/signup.html" -Content @'
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Register | JobPortal</title>
    <link rel="stylesheet" href="{{ url_for('static', filename='css/style.css') }}">
</head>
<body class="auth-page">

    <main class="auth-card">
        <h1>Join JobPortal</h1>
        <p class="auth-subtitle">Create your account</p>

        {% with messages = get_flashed_messages(with_categories=true) %}
            {% for category, message in messages %}
                <div class="alert alert-{{ category }}">{{ message }}</div>
            {% endfor %}
        {% endwith %}

        <form method="POST" action="{{ url_for('signup') }}">

            <div class="form-group">
                <label for="account_type">Account Type</label>
                <select id="account_type" name="account_type" required>
                    <option value="applicant">Applicant</option>
                    <option value="company">Company</option>
                </select>
            </div>

            <div class="form-group">
                <label for="full_name">Full Name</label>
                <input
                    type="text"
                    id="full_name"
                    name="full_name"
                    value="{{ full_name or '' }}"
                    autocomplete="name"
                    required
                >
            </div>

            <div id="companyField" class="form-group hidden">
                <label for="company_name">Company Name</label>
                <input
                    type="text"
                    id="company_name"
                    name="company_name"
                    value="{{ company_name or '' }}"
                >
            </div>

            <div class="form-group">
                <label for="email">Email Address</label>
                <input
                    type="email"
                    id="email"
                    name="email"
                    value="{{ email or '' }}"
                    autocomplete="email"
                    required
                >
            </div>

            <div class="form-group">
                <label for="phone">Phone Number</label>
                <input
                    type="tel"
                    id="phone"
                    name="phone"
                    value="{{ phone or '' }}"
                    autocomplete="tel"
                    required
                >
            </div>

            <div class="form-group">
                <label for="password">Password</label>
                <input
                    type="password"
                    id="password"
                    name="password"
                    minlength="8"
                    maxlength="128"
                    autocomplete="new-password"
                    required
                >
            </div>

            <div class="form-group">
                <label for="confirm_password">Confirm Password</label>
                <input
                    type="password"
                    id="confirm_password"
                    name="confirm_password"
                    minlength="8"
                    maxlength="128"
                    autocomplete="new-password"
                    required
                >
            </div>

            <button type="submit" class="btn btn-primary btn-full">
                Create Account
            </button>

        </form>

        <p class="auth-footer">
            Already registered?
            <a href="{{ url_for('login') }}">Login</a>
        </p>
    </main>

    <script>
        const accountType = document.getElementById("account_type");
        const companyField = document.getElementById("companyField");
        const companyName = document.getElementById("company_name");

        function updateAccountFields() {
            const isCompany = accountType.value === "company";

            companyField.classList.toggle("hidden", !isCompany);
            companyName.required = isCompany;
        }

        accountType.addEventListener("change", updateAccountFields);
        updateAccountFields();
    </script>

</body>
</html>
'@

Write-Host "Part 2 completed: Login and Signup pages." -ForegroundColor Green

# ============================================================
# PART 3: APPLICANT AND COMPANY PANELS
# ============================================================

Write-ProjectFile -FilePath "templates/applicant_dashboard.html" -Content @'
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Applicant Dashboard | JobPortal</title>
    <link rel="stylesheet" href="{{ url_for('static', filename='css/style.css') }}">
</head>
<body>

<div class="dashboard">

    <aside class="sidebar">
        <h2>JobPortal</h2>
        <a href="{{ url_for('applicant_dashboard') }}">Dashboard</a>
        <a href="{{ url_for('jobs') }}">Browse Jobs</a>
        <a href="{{ url_for('my_applications') }}">My Applications</a>
        <a href="{{ url_for('my_interviews') }}">My Interviews</a>
        <a href="{{ url_for('logout') }}">Logout</a>
    </aside>

    <main class="main-content">

        <div class="page-heading">
            <h1>Welcome, {{ session.get('full_name') }}!</h1>
            <p>Manage your applications and career opportunities.</p>
        </div>

        <div class="stats-grid">

            <div class="stat-card">
                <h3>Total Applications</h3>
                <h2>{{ total_applications }}</h2>
            </div>

            <div class="stat-card">
                <h3>Shortlisted</h3>
                <h2>{{ shortlisted }}</h2>
            </div>

        </div>

        <section class="panel">
            <h2>Recent Applications</h2>

            <div class="table-wrapper">
                <table>
                    <thead>
                        <tr>
                            <th>Job</th>
                            <th>Company</th>
                            <th>Date</th>
                            <th>Status</th>
                        </tr>
                    </thead>

                    <tbody>
                        {% for item in recent_applications %}
                        <tr>
                            <td>{{ item.job_title }}</td>
                            <td>{{ item.company_name }}</td>
                            <td>{{ item.application_date }}</td>
                            <td>{{ item.status or 'Pending' }}</td>
                        </tr>
                        {% else %}
                        <tr>
                            <td colspan="4">No applications found.</td>
                        </tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
        </section>

    </main>
</div>

</body>
</html>
'@

Write-ProjectFile -FilePath "templates/company_dashboard.html" -Content @'
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Company Dashboard | JobPortal</title>
    <link rel="stylesheet" href="{{ url_for('static', filename='css/style.css') }}">
</head>
<body>

<div class="dashboard">

    <aside class="sidebar">
        <h2>JobPortal</h2>
        <a href="{{ url_for('company_dashboard') }}">Dashboard</a>
        <a href="{{ url_for('company_jobs') }}">Manage Jobs</a>
        <a href="{{ url_for('company_applications') }}">Applications</a>
        <a href="{{ url_for('logout') }}">Logout</a>
    </aside>

    <main class="main-content">

        <div class="page-heading">
            <h1>Welcome, {{ company.company_name }}!</h1>
            <p>Manage your recruitment activities.</p>
        </div>

        <div class="stats-grid">

            <div class="stat-card">
                <h3>Posted Jobs</h3>
                <h2>{{ total_jobs }}</h2>
            </div>

            <div class="stat-card">
                <h3>Received Applications</h3>
                <h2>{{ total_applications }}</h2>
            </div>

        </div>

        <section class="panel">
            <h2>Your Recent Jobs</h2>

            <div class="table-wrapper">
                <table>
                    <thead>
                        <tr>
                            <th>Job Title</th>
                            <th>Type</th>
                            <th>Location</th>
                            <th>Applications</th>
                        </tr>
                    </thead>

                    <tbody>
                        {% for job in company_jobs %}
                        <tr>
                            <td>{{ job.job_title }}</td>
                            <td>{{ job.job_type or 'Not specified' }}</td>
                            <td>{{ job.location or 'Not specified' }}</td>
                            <td>{{ job.application_count }}</td>
                        </tr>
                        {% else %}
                        <tr>
                            <td colspan="4">No jobs posted yet.</td>
                        </tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
        </section>

    </main>
</div>

</body>
</html>
'@

Write-ProjectFile -FilePath "templates/my_applications.html" -Content @'
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>My Applications | JobPortal</title>
    <link rel="stylesheet" href="{{ url_for('static', filename='css/style.css') }}">
</head>
<body>

<div class="dashboard">

    <aside class="sidebar">
        <h2>JobPortal</h2>
        <a href="{{ url_for('applicant_dashboard') }}">Dashboard</a>
        <a href="{{ url_for('jobs') }}">Browse Jobs</a>
        <a href="{{ url_for('my_applications') }}">My Applications</a>
        <a href="{{ url_for('my_interviews') }}">My Interviews</a>
        <a href="{{ url_for('logout') }}">Logout</a>
    </aside>

    <main class="main-content">
        <div class="page-heading">
            <h1>My Applications</h1>
            <p>Track the status of your job applications.</p>
        </div>

        <section class="panel">
            <div class="table-wrapper">
                <table>
                    <thead>
                        <tr>
                            <th>Job</th>
                            <th>Company</th>
                            <th>Location</th>
                            <th>Date</th>
                            <th>Status</th>
                        </tr>
                    </thead>

                    <tbody>
                        {% for item in applications %}
                        <tr>
                            <td>{{ item.job_title }}</td>
                            <td>{{ item.company_name }}</td>
                            <td>{{ item.location or 'Not specified' }}</td>
                            <td>{{ item.application_date }}</td>
                            <td>{{ item.status or 'Pending' }}</td>
                        </tr>
                        {% else %}
                        <tr>
                            <td colspan="5">You have not applied for any jobs.</td>
                        </tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
        </section>
    </main>

</div>

</body>
</html>
'@

Write-ProjectFile -FilePath "templates/my_interviews.html" -Content @'
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>My Interviews | JobPortal</title>
    <link rel="stylesheet" href="{{ url_for('static', filename='css/style.css') }}">
</head>
<body>

<div class="dashboard">

    <aside class="sidebar">
        <h2>JobPortal</h2>
        <a href="{{ url_for('applicant_dashboard') }}">Dashboard</a>
        <a href="{{ url_for('jobs') }}">Browse Jobs</a>
        <a href="{{ url_for('my_applications') }}">My Applications</a>
        <a href="{{ url_for('my_interviews') }}">My Interviews</a>
        <a href="{{ url_for('logout') }}">Logout</a>
    </aside>

    <main class="main-content">
        <div class="page-heading">
            <h1>My Interviews</h1>
            <p>View your scheduled interviews.</p>
        </div>

        <section class="panel">
            <div class="table-wrapper">
                <table>
                    <thead>
                        <tr>
                            <th>Job</th>
                            <th>Company</th>
                            <th>Interview Date</th>
                            <th>Status</th>
                            <th>Remarks</th>
                        </tr>
                    </thead>

                    <tbody>
                        {% for item in interviews %}
                        <tr>
                            <td>{{ item.job_title }}</td>
                            <td>{{ item.company_name }}</td>
                            <td>{{ item.interview_date or 'Not scheduled' }}</td>
                            <td>{{ item.interview_status or 'Pending' }}</td>
                            <td>{{ item.remarks or '-' }}</td>
                        </tr>
                        {% else %}
                        <tr>
                            <td colspan="5">No interviews scheduled.</td>
                        </tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
        </section>
    </main>

</div>

</body>
</html>
'@

Write-ProjectFile -FilePath "templates/company_jobs.html" -Content @'
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Company Jobs | JobPortal</title>
    <link rel="stylesheet" href="{{ url_for('static', filename='css/style.css') }}">
</head>
<body>

<div class="dashboard">

    <aside class="sidebar">
        <h2>JobPortal</h2>
        <a href="{{ url_for('company_dashboard') }}">Dashboard</a>
        <a href="{{ url_for('company_jobs') }}">Manage Jobs</a>
        <a href="{{ url_for('company_applications') }}">Applications</a>
        <a href="{{ url_for('logout') }}">Logout</a>
    </aside>

    <main class="main-content">
        <div class="page-heading">
            <h1>My Posted Jobs</h1>
            <p>View the jobs associated with your company.</p>
        </div>

        <section class="panel">
            <div class="table-wrapper">
                <table>
                    <thead>
                        <tr>
                            <th>Job Title</th>
                            <th>Type</th>
                            <th>Location</th>
                            <th>Salary</th>
                            <th>Deadline</th>
                            <th>Applications</th>
                        </tr>
                    </thead>

                    <tbody>
                        {% for job in jobs %}
                        <tr>
                            <td>{{ job.job_title }}</td>
                            <td>{{ job.job_type or '-' }}</td>
                            <td>{{ job.location or '-' }}</td>
                            <td>{{ job.salary if job.salary is not none else '-' }}</td>
                            <td>{{ job.application_deadline or '-' }}</td>
                            <td>{{ job.application_count }}</td>
                        </tr>
                        {% else %}
                        <tr>
                            <td colspan="6">You have not posted any jobs.</td>
                        </tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
        </section>
    </main>

</div>

</body>
</html>
'@

Write-ProjectFile -FilePath "templates/company_applications.html" -Content @'
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Received Applications | JobPortal</title>
    <link rel="stylesheet" href="{{ url_for('static', filename='css/style.css') }}">
</head>
<body>

<div class="dashboard">

    <aside class="sidebar">
        <h2>JobPortal</h2>
        <a href="{{ url_for('company_dashboard') }}">Dashboard</a>
        <a href="{{ url_for('company_jobs') }}">Manage Jobs</a>
        <a href="{{ url_for('company_applications') }}">Applications</a>
        <a href="{{ url_for('logout') }}">Logout</a>
    </aside>

    <main class="main-content">
        <div class="page-heading">
            <h1>Received Applications</h1>
            <p>Review applications submitted for your jobs.</p>
        </div>

        <section class="panel">
            <div class="table-wrapper">
                <table>
                    <thead>
                        <tr>
                            <th>Applicant</th>
                            <th>Email</th>
                            <th>Phone</th>
                            <th>Job</th>
                            <th>Date</th>
                            <th>Status</th>
                        </tr>
                    </thead>

                    <tbody>
                        {% for item in applications %}
                        <tr>
                            <td>{{ item.full_name }}</td>
                            <td>{{ item.email }}</td>
                            <td>{{ item.phone or '-' }}</td>
                            <td>{{ item.job_title }}</td>
                            <td>{{ item.application_date }}</td>
                            <td>{{ item.status or 'Pending' }}</td>
                        </tr>
                        {% else %}
                        <tr>
                            <td colspan="6">No applications received.</td>
                        </tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
        </section>
    </main>

</div>

</body>
</html>
'@

Write-Host "Part 3 completed: Applicant and Company pages." -ForegroundColor Green

# ============================================================
# PART 4: COMPANY FORM
# ============================================================

Write-ProjectFile -FilePath "templates/company_form.html" -Content @'
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ "Edit Company" if company else "Add Company" }} | JobPortal</title>
    <link rel="stylesheet" href="{{ url_for('static', filename='css/style.css') }}">
</head>
<body>

<div class="form-page">

    <main class="form-card">
        <h1>{{ "Edit Company" if company else "Add New Company" }}</h1>
        <p class="muted">Enter the company information below.</p>

        <form method="POST">

            <div class="form-group">
                <label for="company_name">Company Name</label>
                <input
                    type="text"
                    id="company_name"
                    name="company_name"
                    value="{{ company.company_name if company else '' }}"
                    required
                >
            </div>

            <div class="form-group">
                <label for="industry">Industry</label>
                <input
                    type="text"
                    id="industry"
                    name="industry"
                    value="{{ company.industry if company else '' }}"
                    placeholder="Information Technology"
                >
            </div>

            <div class="form-group">
                <label for="location">Location</label>
                <input
                    type="text"
                    id="location"
                    name="location"
                    value="{{ company.location if company else '' }}"
                >
            </div>

            <div class="form-group">
                <label for="email">Email</label>
                <input
                    type="email"
                    id="email"
                    name="email"
                    value="{{ company.email if company else '' }}"
                >
            </div>

            <div class="form-group">
                <label for="phone">Phone</label>
                <input
                    type="text"
                    id="phone"
                    name="phone"
                    value="{{ company.phone if company else '' }}"
                >
            </div>

            <div class="form-actions">
                <button type="submit" class="btn btn-primary">
                    {{ "Update Company" if company else "Save Company" }}
                </button>

                <a href="{{ url_for('companies') }}" class="btn btn-secondary">
                    Cancel
                </a>
            </div>

        </form>
    </main>

</div>

</body>
</html>
'@

# ============================================================
# PART 5: COMPLETE WEBSITE CSS
# ============================================================

Write-ProjectFile -FilePath "static/css/style.css" -Content @'
/* =========================================================
   GLOBAL STYLES
========================================================= */

* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

:root {
    --primary: #173b75;
    --primary-dark: #102c59;
    --secondary: #16a6a1;
    --background: #f4f6fa;
    --white: #ffffff;
    --text: #253047;
    --muted: #778196;
    --border: #e1e6ef;
    --success: #16834b;
    --danger: #b42318;
}

body {
    font-family: Arial, Helvetica, sans-serif;
    background: var(--background);
    color: var(--text);
    line-height: 1.6;
}

a {
    color: inherit;
    text-decoration: none;
}

button,
input,
select,
textarea {
    font: inherit;
}

button,
.btn {
    display: inline-block;
    border: none;
    border-radius: 7px;
    padding: 11px 18px;
    cursor: pointer;
    font-weight: 600;
    text-align: center;
    transition: 0.2s ease;
}

.btn-primary {
    background: var(--primary);
    color: var(--white);
}

.btn-primary:hover {
    background: var(--primary-dark);
}

.btn-secondary {
    background: #e5e9f0;
    color: var(--text);
}

.btn-secondary:hover {
    background: #d5dce7;
}

.btn-full {
    width: 100%;
}

/* =========================================================
   LOGIN AND SIGNUP
========================================================= */

.auth-page {
    min-height: 100vh;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 25px 15px;
    background: #eef2f8;
}

.auth-card {
    width: 100%;
    max-width: 460px;
    padding: 35px;
    background: var(--white);
    border-radius: 14px;
    box-shadow: 0 8px 30px rgba(20, 35, 60, 0.08);
}

.auth-card h1 {
    color: var(--primary);
    text-align: center;
    margin-bottom: 5px;
}

.auth-subtitle {
    color: var(--muted);
    text-align: center;
    margin-bottom: 25px;
}

.auth-footer {
    text-align: center;
    margin-top: 20px;
    color: var(--muted);
}

.auth-footer a {
    color: var(--primary);
    font-weight: 600;
}

.hidden {
    display: none !important;
}

/* =========================================================
   FORMS
========================================================= */

.form-page {
    min-height: 100vh;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 30px 16px;
}

.form-card {
    width: 100%;
    max-width: 560px;
    padding: 32px;
    background: var(--white);
    border-radius: 12px;
    box-shadow: 0 5px 25px rgba(20, 35, 60, 0.08);
}

.form-card h1 {
    color: var(--primary);
    margin-bottom: 5px;
}

.muted {
    color: var(--muted);
    margin-bottom: 24px;
}

.form-group {
    margin-bottom: 18px;
}

.form-group label {
    display: block;
    margin-bottom: 7px;
    font-weight: 600;
}

.form-group input,
.form-group select,
.form-group textarea,
.auth-card input,
.auth-card select {
    width: 100%;
    padding: 12px;
    border: 1px solid #d7deea;
    border-radius: 7px;
    outline: none;
    background: var(--white);
}

.form-group input:focus,
.form-group select:focus,
.form-group textarea:focus,
.auth-card input:focus,
.auth-card select:focus {
    border-color: var(--secondary);
    box-shadow: 0 0 0 3px rgba(22, 166, 161, 0.1);
}

.form-actions {
    display: flex;
    gap: 10px;
    flex-wrap: wrap;
    margin-top: 24px;
}

.form-actions .btn {
    flex: 1;
}

/* =========================================================
   DASHBOARD LAYOUT
========================================================= */

.dashboard {
    display: flex;
    min-height: 100vh;
}

.sidebar {
    width: 250px;
    min-width: 250px;
    min-height: 100vh;
    padding: 25px 16px;
    background: var(--primary);
    color: var(--white);
}

.sidebar h2 {
    padding: 0 12px;
    margin-bottom: 30px;
    font-size: 25px;
}

.sidebar a {
    display: block;
    padding: 12px 14px;
    margin-bottom: 7px;
    border-radius: 7px;
    color: #e8efff;
    transition: 0.2s ease;
}

.sidebar a:hover {
    background: rgba(255, 255, 255, 0.15);
    color: var(--white);
}

.main-content {
    flex: 1;
    min-width: 0;
    padding: 35px;
}

.page-heading {
    margin-bottom: 28px;
}

.page-heading h1 {
    color: var(--primary);
    font-size: 28px;
    margin-bottom: 5px;
}

.page-heading p {
    color: var(--muted);
}

/* =========================================================
   DASHBOARD STATISTICS
========================================================= */

.stats-grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(180px, 1fr));
    gap: 20px;
    margin-bottom: 28px;
}

.stat-card {
    background: var(--white);
    padding: 24px;
    border-radius: 11px;
    border: 1px solid var(--border);
    box-shadow: 0 3px 12px rgba(20, 35, 60, 0.04);
}

.stat-card h3 {
    color: var(--muted);
    font-size: 15px;
    font-weight: 600;
}

.stat-card h2 {
    color: var(--primary);
    font-size: 32px;
    margin-top: 8px;
}

/* =========================================================
   PANELS AND TABLES
========================================================= */

.panel {
    background: var(--white);
    padding: 24px;
    margin-bottom: 25px;
    border: 1px solid var(--border);
    border-radius: 11px;
    box-shadow: 0 3px 12px rgba(20, 35, 60, 0.04);
}

.panel h2 {
    color: var(--primary);
    font-size: 20px;
    margin-bottom: 18px;
}

.table-wrapper {
    width: 100%;
    overflow-x: auto;
}

table {
    width: 100%;
    border-collapse: collapse;
    min-width: 600px;
}

th,
td {
    padding: 13px 15px;
    text-align: left;
    border-bottom: 1px solid var(--border);
}

th {
    background: #f1f5fb;
    color: var(--primary);
    font-size: 14px;
    font-weight: 700;
}

td {
    color: var(--text);
    font-size: 14px;
}

tbody tr:hover {
    background: #f8fafc;
}

tbody tr:last-child td {
    border-bottom: none;
}

/* =========================================================
   ALERT MESSAGES
========================================================= */

.alert {
    padding: 12px 15px;
    border-radius: 7px;
    margin-bottom: 18px;
    font-size: 14px;
}

.alert-success {
    background: #e6f6ed;
    color: #17683a;
}

.alert-error,
.alert-danger {
    background: #fdeaea;
    color: #a52a2a;
}

.alert-warning {
    background: #fff4dc;
    color: #805b12;
}

.alert-info {
    background: #e8f2ff;
    color: #2457a7;
}

/* =========================================================
   RESPONSIVE DESIGN
========================================================= */

@media (max-width: 900px) {

    .sidebar {
        width: 210px;
        min-width: 210px;
    }

    .main-content {
        padding: 25px;
    }
}

@media (max-width: 650px) {

    .dashboard {
        flex-direction: column;
    }

    .sidebar {
        width: 100%;
        min-width: 100%;
        min-height: auto;
        padding: 15px;
    }

    .sidebar h2 {
        margin-bottom: 12px;
    }

    .sidebar a {
        display: inline-block;
        margin: 3px;
        padding: 9px 11px;
    }

    .main-content {
        padding: 20px 14px;
    }

    .stats-grid {
        grid-template-columns: 1fr;
    }

    .auth-card,
    .form-card {
        padding: 23px;
    }

    .form-actions {
        flex-direction: column;
    }

    .page-heading h1 {
        font-size: 23px;
    }
}
'@

# ============================================================
# PART 6: HOME PAGE AND 404 PAGE
# ============================================================

Write-ProjectFile -FilePath "templates/index.html" -Content @'
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>JobPortal | Find Your Career</title>
    <link rel="stylesheet" href="{{ url_for('static', filename='css/style.css') }}">
</head>
<body>

<header style="background:#173b75;color:white;padding:18px 7%;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:15px;">

    <h2>JobPortal</h2>

    <nav style="display:flex;gap:18px;flex-wrap:wrap;">
        <a href="{{ url_for('home') }}" style="color:white;">Home</a>
        <a href="{{ url_for('jobs') }}" style="color:white;">Jobs</a>
        <a href="{{ url_for('companies') }}" style="color:white;">Companies</a>
        <a href="{{ url_for('login') }}" style="color:white;">Login</a>
        <a href="{{ url_for('signup') }}" style="color:white;">Register</a>
    </nav>

</header>

<main style="min-height:65vh;display:flex;align-items:center;justify-content:center;text-align:center;padding:40px 20px;">

    <div style="max-width:750px;">

        <h1 style="font-size:clamp(32px,5vw,52px);color:#173b75;margin-bottom:18px;">
            Find Your Dream Job
        </h1>

        <p style="font-size:18px;color:#68758a;margin-bottom:28px;">
            Connect with companies, explore job opportunities,
            and take the next step in your career.
        </p>

        <a href="{{ url_for('jobs') }}" class="btn btn-primary">
            Explore Jobs
        </a>

        <a href="{{ url_for('signup') }}" class="btn btn-secondary">
            Create Account
        </a>

    </div>

</main>

<footer style="background:#173b75;color:white;text-align:center;padding:22px;">
    JobPortal | Job Recruitment Management System
</footer>

</body>
</html>
'@

Write-ProjectFile -FilePath "templates/404.html" -Content @'
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Page Not Found | JobPortal</title>
    <link rel="stylesheet" href="{{ url_for('static', filename='css/style.css') }}">
</head>
<body>

    <main class="form-page">

        <div class="form-card" style="text-align:center;">

            <h1 style="font-size:64px;">404</h1>

            <h2>Page Not Found</h2>

            <p class="muted">
                The page you are looking for does not exist.
            </p>

            <a href="{{ url_for('home') }}" class="btn btn-primary">
                Back to Home
            </a>

        </div>

    </main>

</body>
</html>
'@

# ============================================================
# PART 7: FINAL PROJECT VALIDATION
# ============================================================

$RequiredFiles = @(
    "app.py",
    "config.py",
    "requirements.txt",
    ".env",
    "templates/login.html",
    "templates/signup.html",
    "templates/index.html",
    "templates/404.html",
    "templates/applicant_dashboard.html",
    "templates/company_dashboard.html",
    "templates/my_applications.html",
    "templates/my_interviews.html",
    "templates/company_jobs.html",
    "templates/company_applications.html",
    "templates/company_form.html",
    "static/css/style.css"
)

$MissingFiles = @()

foreach ($File in $RequiredFiles) {

    if (!(Test-Path (Join-Path $ProjectPath $File))) {
        $MissingFiles += $File
    }
}

Write-Host ""

if ($MissingFiles.Count -gt 0) {

    Write-Host "Some required files are missing:" -ForegroundColor Red

    foreach ($File in $MissingFiles) {
        Write-Host " - $File" -ForegroundColor Red
    }

    throw "Project validation failed. Check the missing files above."
}

Write-Host "All required files are present." -ForegroundColor Green

Write-Host ""
Write-Host "============================================" -ForegroundColor Cyan
Write-Host " PROJECT SETUP FILES CREATED SUCCESSFULLY" -ForegroundColor Green
Write-Host "============================================" -ForegroundColor Cyan

Write-Host "Backup: $BackupName" -ForegroundColor Yellow
Write-Host "Database was not modified." -ForegroundColor Yellow
Write-Host ".env was not modified." -ForegroundColor Yellow
Write-Host "============================================" -ForegroundColor Cyan