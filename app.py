
import os
from functools import wraps

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    session,
    jsonify,
    abort
)

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from psycopg.errors import UniqueViolation

from config import get_db_connection


# =====================================================
# FLASK CONFIGURATION
# =====================================================

app = Flask(__name__)

app.secret_key = os.getenv(
    "SECRET_KEY",
    "local-development-key-change-before-deployment"
)

app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = (
    os.getenv("COOKIE_SECURE", "0") == "1"
)
app.config["PERMANENT_SESSION_LIFETIME"] = 28800


# =====================================================
# AUTHENTICATION HELPERS
# =====================================================

def login_required(function):

    @wraps(function)
    def wrapper(*args, **kwargs):

        if not session.get("user_id"):
            flash("Please login first.", "error")
            return redirect(url_for("login"))

        return function(*args, **kwargs)

    return wrapper


def role_required(*roles):

    def decorator(function):

        @wraps(function)
        @login_required
        def wrapper(*args, **kwargs):

            if session.get("role") not in roles:
                flash(
                    "You are not authorized to access this page.",
                    "error"
                )
                return redirect(url_for("home"))

            return function(*args, **kwargs)

        return wrapper

    return decorator


def admin_required(function):
    return role_required("admin")(function)


def applicant_required(function):
    return role_required("applicant")(function)


def company_required(function):
    return role_required("company")(function)


def redirect_by_role():

    role = session.get("role")

    if role == "admin":
        return redirect(url_for("dashboard"))

    if role == "applicant":
        return redirect(url_for("applicant_dashboard"))

    if role == "company":
        return redirect(url_for("company_dashboard"))

    session.clear()

    return redirect(url_for("login"))


@app.context_processor
def inject_user():

    return {
        "current_user": {
            "user_id": session.get("user_id"),
            "full_name": session.get("full_name"),
            "email": session.get("email"),
            "role": session.get("role")
        } if session.get("user_id") else None
    }


# =====================================================
# HOME
# =====================================================

@app.route("/")
def home():

    if session.get("user_id"):
        return redirect_by_role()

    return render_template("index.html")

# =====================================================
# SIGNUP
# =====================================================

@app.route("/signup", methods=["GET", "POST"])
@app.route("/signup.html", methods=["GET", "POST"])
def signup():

    if session.get("user_id"):
        return redirect_by_role()

    if request.method == "GET":
        return render_template("signup.html")

    account_type = request.form.get(
        "account_type", "applicant"
    ).strip().lower()

    full_name = request.form.get(
        "full_name", ""
    ).strip()

    company_name = request.form.get(
        "company_name", ""
    ).strip()

    email = request.form.get(
        "email", ""
    ).strip().lower()

    phone = request.form.get(
        "phone", ""
    ).strip()

    password = request.form.get("password", "")

    confirm_password = request.form.get(
        "confirm_password", ""
    )

    form_data = {
        "account_type": account_type,
        "full_name": full_name,
        "company_name": company_name,
        "email": email,
        "phone": phone
    }

    if account_type not in ["applicant", "company"]:

        return render_template(
            "signup.html",
            signup_message="Invalid account type.",
            **form_data
        ), 400

    if not all([full_name, email, phone, password]):

        return render_template(
            "signup.html",
            signup_message="Please fill in all required fields.",
            **form_data
        ), 400

    if account_type == "company" and not company_name:

        return render_template(
            "signup.html",
            signup_message="Company name is required.",
            **form_data
        ), 400

    if len(password) < 8 or len(password) > 128:

        return render_template(
            "signup.html",
            signup_message="Password must be 8 to 128 characters.",
            **form_data
        ), 400

    if password != confirm_password:

        return render_template(
            "signup.html",
            signup_message="Passwords do not match.",
            **form_data
        ), 400

    connection = None

    try:

        connection = get_db_connection()

        password_hash = generate_password_hash(password)

        with connection.cursor() as cursor:

            cursor.execute("""
                INSERT INTO users
                (
                    full_name,
                    email,
                    password_hash,
                    role
                )
                VALUES (%s, %s, %s, %s)
                RETURNING user_id
            """, (
                full_name,
                email,
                password_hash,
                account_type
            ))

            user_id = cursor.fetchone()["user_id"]

            if account_type == "applicant":

                cursor.execute("""
                    SELECT applicant_id, user_id
                    FROM applicants
                    WHERE LOWER(email) = %s
                    LIMIT 1
                """, (email,))

                existing = cursor.fetchone()

                if existing:

                    if existing["user_id"] is not None:

                        connection.rollback()

                        return render_template(
                            "signup.html",
                            signup_message=(
                                "An applicant profile already uses this email."
                            ),
                            **form_data
                        ), 409

                    cursor.execute("""
                        UPDATE applicants
                        SET
                            user_id = %s,
                            full_name = %s,
                            phone = %s
                        WHERE applicant_id = %s
                    """, (
                        user_id,
                        full_name,
                        phone,
                        existing["applicant_id"]
                    ))

                else:

                    cursor.execute("""
                        INSERT INTO applicants
                        (
                            full_name,
                            email,
                            phone,
                            user_id
                        )
                        VALUES (%s, %s, %s, %s)
                    """, (
                        full_name,
                        email,
                        phone,
                        user_id
                    ))

            else:

                cursor.execute("""
                    SELECT company_id, user_id
                    FROM companies
                    WHERE LOWER(COALESCE(email, '')) = %s
                    LIMIT 1
                """, (email,))

                existing = cursor.fetchone()

                if existing:

                    if existing["user_id"] is not None:

                        connection.rollback()

                        return render_template(
                            "signup.html",
                            signup_message=(
                                "A company profile already uses this email."
                            ),
                            **form_data
                        ), 409

                    cursor.execute("""
                        UPDATE companies
                        SET
                            user_id = %s,
                            company_name = %s,
                            phone = %s
                        WHERE company_id = %s
                    """, (
                        user_id,
                        company_name,
                        phone,
                        existing["company_id"]
                    ))

                else:

                    cursor.execute("""
                        INSERT INTO companies
                        (
                            company_name,
                            email,
                            phone,
                            user_id
                        )
                        VALUES (%s, %s, %s, %s)
                    """, (
                        company_name,
                        email,
                        phone,
                        user_id
                    ))

        connection.commit()

        flash(
            "Account created successfully. Please login.",
            "success"
        )

        return redirect(url_for("login"))

    except UniqueViolation:

        if connection:
            connection.rollback()

        return render_template(
            "signup.html",
            signup_message="This email is already registered.",
            **form_data
        ), 409

    except Exception:

        if connection:
            connection.rollback()

        app.logger.exception("Signup Error")

        return render_template(
            "signup.html",
            signup_message="Unable to create your account.",
            **form_data
        ), 500

    finally:

        if connection:
            connection.close()


# =====================================================
# LOGIN
# =====================================================

@app.route("/login", methods=["GET", "POST"])
@app.route("/login.html", methods=["GET", "POST"])
def login():

    if session.get("user_id"):
        return redirect_by_role()

    if request.method == "GET":
        return render_template("login.html")

    email = request.form.get(
        "email", ""
    ).strip().lower()

    password = request.form.get("password", "")

    if not email or not password or len(password) > 128:

        return render_template(
            "login.html",
            login_message="Please enter valid login details."
        ), 400

    connection = None

    try:

        connection = get_db_connection()

        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT
                    user_id,
                    full_name,
                    email,
                    password_hash,
                    role
                FROM users
                WHERE LOWER(email) = %s
                LIMIT 1
            """, (email,))

            user = cursor.fetchone()

        if not user:

            return render_template(
                "login.html",
                login_message="Incorrect email or password."
            ), 401

        if not check_password_hash(
            user["password_hash"],
            password
        ):

            return render_template(
                "login.html",
                login_message="Incorrect email or password."
            ), 401

        if user["role"] not in [
            "admin",
            "applicant",
            "company"
        ]:

            return render_template(
                "login.html",
                login_message="Unsupported account role."
            ), 403

        session.clear()

        session.permanent = True

        session["user_id"] = user["user_id"]
        session["full_name"] = user["full_name"]
        session["email"] = user["email"]
        session["role"] = user["role"]

        flash("Login successful.", "success")

        return redirect_by_role()

    except Exception:

        app.logger.exception("Login Error")

        return render_template(
            "login.html",
            login_message="Unable to login. Please try again."
        ), 500

    finally:

        if connection:
            connection.close()


# =====================================================
# LOGOUT
# =====================================================

@app.route("/logout", methods=["GET", "POST"])
def logout():

    session.clear()

    flash("You have been logged out.", "success")

    return redirect(url_for("login"))


# =====================================================
# ADMIN DASHBOARD
# =====================================================

@app.route("/dashboard")
@app.route("/dashboard.html")
@admin_required
def dashboard():

    connection = None

    try:

        connection = get_db_connection()

        with connection.cursor() as cursor:

            cursor.execute(
                "SELECT COUNT(*) AS total FROM applicants"
            )
            total_applicants = cursor.fetchone()["total"]

            cursor.execute(
                "SELECT COUNT(*) AS total FROM companies"
            )
            total_companies = cursor.fetchone()["total"]

            cursor.execute(
                "SELECT COUNT(*) AS total FROM jobs"
            )
            total_jobs = cursor.fetchone()["total"]

            cursor.execute(
                "SELECT COUNT(*) AS total FROM applications"
            )
            total_applications = cursor.fetchone()["total"]

            cursor.execute("""
                SELECT
                    j.job_id,
                    j.job_title,
                    j.job_type,
                    j.location,
                    j.salary,
                    j.posted_date,
                    c.company_name
                FROM jobs j
                LEFT JOIN companies c
                    ON c.company_id = j.company_id
                ORDER BY j.job_id DESC
                LIMIT 5
            """)

            recent_jobs = cursor.fetchall()

        return render_template(
            "dashboard.html",
            total_applicants=total_applicants,
            total_companies=total_companies,
            total_jobs=total_jobs,
            total_applications=total_applications,
            recent_jobs=recent_jobs
        )

    except Exception:

        app.logger.exception("Dashboard Error")

        return "Unable to load dashboard.", 500

    finally:

        if connection:
            connection.close()


# =====================================================
# APPLICANT DASHBOARD
# =====================================================

@app.route("/applicant/dashboard")
@applicant_required
def applicant_dashboard():

    connection = None

    try:

        connection = get_db_connection()

        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT applicant_id
                FROM applicants
                WHERE user_id = %s
            """, (session["user_id"],))

            applicant = cursor.fetchone()

            if not applicant:
                abort(404)

            applicant_id = applicant["applicant_id"]

            cursor.execute("""
                SELECT COUNT(*) AS total
                FROM applications
                WHERE applicant_id = %s
            """, (applicant_id,))

            total_applications = cursor.fetchone()["total"]

            cursor.execute("""
                SELECT COUNT(*) AS total
                FROM applications
                WHERE applicant_id = %s
                AND LOWER(COALESCE(status, '')) = 'shortlisted'
            """, (applicant_id,))

            shortlisted = cursor.fetchone()["total"]

            cursor.execute("""
                SELECT
                    ap.application_id,
                    ap.application_date,
                    ap.status,
                    j.job_title,
                    c.company_name
                FROM applications ap
                JOIN jobs j ON j.job_id = ap.job_id
                JOIN companies c ON c.company_id = j.company_id
                WHERE ap.applicant_id = %s
                ORDER BY ap.application_id DESC
                LIMIT 5
            """, (applicant_id,))

            recent_applications = cursor.fetchall()

        return render_template(
            "applicant_dashboard.html",
            total_applications=total_applications,
            shortlisted=shortlisted,
            recent_applications=recent_applications
        )

    except Exception:

        app.logger.exception("Applicant Dashboard Error")

        return "Unable to load applicant dashboard.", 500

    finally:

        if connection:
            connection.close()


# =====================================================
# COMPANY DASHBOARD
# =====================================================

@app.route("/company/dashboard")
@company_required
def company_dashboard():

    connection = None

    try:

        connection = get_db_connection()

        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT company_id, company_name
                FROM companies
                WHERE user_id = %s
            """, (session["user_id"],))

            company = cursor.fetchone()

            if not company:
                abort(404)

            company_id = company["company_id"]

            cursor.execute("""
                SELECT COUNT(*) AS total
                FROM jobs
                WHERE company_id = %s
            """, (company_id,))

            total_jobs = cursor.fetchone()["total"]

            cursor.execute("""
                SELECT COUNT(*) AS total
                FROM applications ap
                JOIN jobs j ON j.job_id = ap.job_id
                WHERE j.company_id = %s
            """, (company_id,))

            total_applications = cursor.fetchone()["total"]

            cursor.execute("""
                SELECT
                    j.job_id,
                    j.job_title,
                    j.job_type,
                    j.location,
                    j.posted_date,
                    COUNT(ap.application_id) AS application_count
                FROM jobs j
                LEFT JOIN applications ap
                    ON ap.job_id = j.job_id
                WHERE j.company_id = %s
                GROUP BY j.job_id
                ORDER BY j.job_id DESC
                LIMIT 5
            """, (company_id,))

            company_jobs = cursor.fetchall()

        return render_template(
            "company_dashboard.html",
            company=company,
            total_jobs=total_jobs,
            total_applications=total_applications,
            company_jobs=company_jobs
        )

    except Exception:

        app.logger.exception("Company Dashboard Error")

        return "Unable to load company dashboard.", 500

    finally:

        if connection:
            connection.close()


# =====================================================
# PUBLIC JOBS
# =====================================================

@app.route("/jobs")
@app.route("/jobs.html")
def jobs():

    connection = None

    try:

        connection = get_db_connection()

        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT
                    j.job_id,
                    j.company_id,
                    j.job_title,
                    j.job_type,
                    j.location,
                    j.salary,
                    j.posted_date,
                    j.application_deadline,
                    j.department_id,
                    c.company_name,
                    c.industry
                FROM jobs j
                LEFT JOIN companies c
                    ON c.company_id = j.company_id
                ORDER BY j.job_id DESC
            """)

            all_jobs = cursor.fetchall()

        return render_template(
            "jobs.html",
            jobs=all_jobs
        )

    except Exception:

        app.logger.exception("Jobs Error")

        return "Unable to load jobs.", 500

    finally:

        if connection:
            connection.close()


# =====================================================
# PUBLIC COMPANIES
# =====================================================

@app.route("/companies")
@app.route("/companies.html")
def companies():

    connection = None

    try:

        connection = get_db_connection()

        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT
                    c.company_id,
                    c.company_name,
                    c.industry,
                    c.location,
                    c.email,
                    c.phone,
                    COUNT(j.job_id) AS total_jobs
                FROM companies c
                LEFT JOIN jobs j
                    ON j.company_id = c.company_id
                GROUP BY c.company_id
                ORDER BY c.company_id DESC
            """)

            all_companies = cursor.fetchall()

        return render_template(
            "companies.html",
            companies=all_companies
        )

    except Exception:

        app.logger.exception("Companies Error")

        return "Unable to load companies.", 500

    finally:

        if connection:
            connection.close()


# =====================================================
# ADMIN: ADD COMPANY
# =====================================================

@app.route("/companies/add", methods=["GET", "POST"])
@admin_required
def add_company():

    if request.method == "POST":

        company_name = request.form.get(
            "company_name", ""
        ).strip()

        industry = request.form.get(
            "industry", ""
        ).strip()

        location = request.form.get(
            "location", ""
        ).strip()

        email = request.form.get(
            "email", ""
        ).strip().lower()

        phone = request.form.get(
            "phone", ""
        ).strip()

        if not company_name:

            flash("Company name is required.", "error")

            return redirect(url_for("add_company"))

        connection = None

        try:

            connection = get_db_connection()

            with connection.cursor() as cursor:

                cursor.execute("""
                    INSERT INTO companies
                    (
                        company_name,
                        industry,
                        location,
                        email,
                        phone
                    )
                    VALUES (%s, %s, %s, %s, %s)
                """, (
                    company_name,
                    industry or None,
                    location or None,
                    email or None,
                    phone or None
                ))

            connection.commit()

            flash(
                "Company added successfully.",
                "success"
            )

            return redirect(url_for("companies"))

        except Exception:

            if connection:
                connection.rollback()

            app.logger.exception("Add Company Error")

            flash("Unable to add company.", "error")

        finally:

            if connection:
                connection.close()

    return render_template(
        "company_form.html",
        company=None
    )


# =====================================================
# ADMIN: EDIT COMPANY
# =====================================================

@app.route(
    "/companies/edit/<int:company_id>",
    methods=["GET", "POST"]
)
@admin_required
def edit_company(company_id):

    connection = None

    try:

        connection = get_db_connection()

        if request.method == "POST":

            company_name = request.form.get(
                "company_name", ""
            ).strip()

            industry = request.form.get(
                "industry", ""
            ).strip()

            location = request.form.get(
                "location", ""
            ).strip()

            email = request.form.get(
                "email", ""
            ).strip().lower()

            phone = request.form.get(
                "phone", ""
            ).strip()

            if not company_name:

                flash("Company name is required.", "error")

                return redirect(
                    url_for(
                        "edit_company",
                        company_id=company_id
                    )
                )

            with connection.cursor() as cursor:

                cursor.execute("""
                    UPDATE companies
                    SET
                        company_name = %s,
                        industry = %s,
                        location = %s,
                        email = %s,
                        phone = %s
                    WHERE company_id = %s
                    RETURNING company_id
                """, (
                    company_name,
                    industry or None,
                    location or None,
                    email or None,
                    phone or None,
                    company_id
                ))

                updated = cursor.fetchone()

            if not updated:

                connection.rollback()

                flash("Company not found.", "error")

                return redirect(url_for("companies"))

            connection.commit()

            flash(
                "Company updated successfully.",
                "success"
            )

            return redirect(url_for("companies"))

        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT
                    company_id,
                    company_name,
                    industry,
                    location,
                    email,
                    phone
                FROM companies
                WHERE company_id = %s
            """, (company_id,))

            company = cursor.fetchone()

        if not company:

            flash("Company not found.", "error")

            return redirect(url_for("companies"))

        return render_template(
            "company_form.html",
            company=company
        )

    except Exception:

        if connection:
            connection.rollback()

        app.logger.exception("Edit Company Error")

        return "Unable to edit company.", 500

    finally:

        if connection:
            connection.close()


# =====================================================
# ADMIN: DELETE COMPANY
# =====================================================

@app.route(
    "/companies/delete/<int:company_id>",
    methods=["POST"]
)
@admin_required
def delete_company(company_id):

    connection = None

    try:

        connection = get_db_connection()

        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT COUNT(*) AS total
                FROM jobs
                WHERE company_id = %s
            """, (company_id,))

            total_jobs = cursor.fetchone()["total"]

            if total_jobs > 0:

                flash(
                    "Company has related jobs and cannot be deleted.",
                    "error"
                )

                return redirect(url_for("companies"))

            cursor.execute("""
                DELETE FROM companies
                WHERE company_id = %s
                RETURNING company_id
            """, (company_id,))

            deleted = cursor.fetchone()

        if deleted:

            connection.commit()

            flash(
                "Company deleted successfully.",
                "success"
            )

        else:

            connection.rollback()

            flash("Company not found.", "error")

    except Exception:

        if connection:
            connection.rollback()

        app.logger.exception("Delete Company Error")

        flash("Unable to delete company.", "error")

    finally:

        if connection:
            connection.close()

    return redirect(url_for("companies"))


# =====================================================
# ADMIN: APPLICANTS
# =====================================================

@app.route("/applicants")
@app.route("/applicants.html")
@admin_required
def applicants():

    connection = None

    try:

        connection = get_db_connection()

        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT
                    a.applicant_id,
                    a.full_name,
                    a.email,
                    a.phone,
                    a.education,
                    a.experience_years,
                    COUNT(ap.application_id) AS total_applications
                FROM applicants a
                LEFT JOIN applications ap
                    ON ap.applicant_id = a.applicant_id
                GROUP BY a.applicant_id
                ORDER BY a.applicant_id DESC
            """)

            all_applicants = cursor.fetchall()

        return render_template(
            "applicants.html",
            applicants=all_applicants
        )

    except Exception:

        app.logger.exception("Applicants Error")

        return "Unable to load applicants.", 500

    finally:

        if connection:
            connection.close()


# =====================================================
# ADMIN: APPLICATIONS
# =====================================================

@app.route("/applications")
@app.route("/applications.html")
@admin_required
def applications():

    connection = None

    try:

        connection = get_db_connection()

        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT
                    ap.application_id,
                    ap.applicant_id,
                    ap.job_id,
                    ap.application_date,
                    ap.status,
                    a.full_name,
                    a.email,
                    j.job_title,
                    c.company_name
                FROM applications ap
                LEFT JOIN applicants a
                    ON a.applicant_id = ap.applicant_id
                LEFT JOIN jobs j
                    ON j.job_id = ap.job_id
                LEFT JOIN companies c
                    ON c.company_id = j.company_id
                ORDER BY ap.application_id DESC
            """)

            all_applications = cursor.fetchall()

        return render_template(
            "applications.html",
            applications=all_applications
        )

    except Exception:

        app.logger.exception("Applications Error")

        return "Unable to load applications.", 500

    finally:

        if connection:
            connection.close()


# =====================================================
# ADMIN: INTERVIEWS
# =====================================================

@app.route("/interviews")
@app.route("/interviews.html")
@admin_required
def interviews():

    connection = None

    try:

        connection = get_db_connection()

        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT
                    i.interview_id,
                    i.application_id,
                    i.interview_date,
                    i.interview_status,
                    i.remarks,
                    a.full_name,
                    j.job_title,
                    c.company_name
                FROM interviews i
                LEFT JOIN applications ap
                    ON ap.application_id = i.application_id
                LEFT JOIN applicants a
                    ON a.applicant_id = ap.applicant_id
                LEFT JOIN jobs j
                    ON j.job_id = ap.job_id
                LEFT JOIN companies c
                    ON c.company_id = j.company_id
                ORDER BY i.interview_id DESC
            """)

            all_interviews = cursor.fetchall()

        return render_template(
            "interviews.html",
            interviews=all_interviews
        )

    except Exception:

        app.logger.exception("Interviews Error")

        return "Unable to load interviews.", 500

    finally:

        if connection:
            connection.close()


# =====================================================
# ADMIN: SKILLS
# =====================================================

@app.route("/skills")
@app.route("/skills.html")
@admin_required
def skills():

    connection = None

    try:

        connection = get_db_connection()

        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT
                    s.skill_id,
                    s.skill_name,
                    COUNT(DISTINCT aps.applicant_id)
                        AS total_applicants
                FROM skills s
                LEFT JOIN applicant_skills aps
                    ON aps.skill_id = s.skill_id
                GROUP BY s.skill_id
                ORDER BY s.skill_id DESC
            """)

            all_skills = cursor.fetchall()

        return render_template(
            "skills.html",
            skills=all_skills
        )

    except Exception:

        app.logger.exception("Skills Error")

        return "Unable to load skills.", 500

    finally:

        if connection:
            connection.close()


# =====================================================
# ADMIN: SETTINGS
# =====================================================

@app.route("/settings")
@app.route("/settings.html")
@login_required
def settings():

    return render_template("settings.html")


# =====================================================
# APPLICANT: APPLY FOR JOB
# =====================================================

@app.route("/apply/<int:job_id>", methods=["POST"])
@applicant_required
def apply_for_job(job_id):

    connection = None

    try:

        connection = get_db_connection()

        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT applicant_id
                FROM applicants
                WHERE user_id = %s
            """, (session["user_id"],))

            applicant = cursor.fetchone()

            if not applicant:
                abort(404)

            cursor.execute("""
                SELECT job_id
                FROM jobs
                WHERE job_id = %s
            """, (job_id,))

            job = cursor.fetchone()

            if not job:

                flash("Job not found.", "error")

                return redirect(url_for("jobs"))

            cursor.execute("""
                INSERT INTO applications
                (
                    applicant_id,
                    job_id,
                    application_date,
                    status
                )
                VALUES (%s, %s, CURRENT_DATE, 'Pending')
                ON CONFLICT DO NOTHING
                RETURNING application_id
            """, (
                applicant["applicant_id"],
                job_id
            ))

            result = cursor.fetchone()

        if result:

            connection.commit()

            flash(
                "Application submitted successfully.",
                "success"
            )

        else:

            connection.rollback()

            flash(
                "You may have already applied for this job.",
                "info"
            )

        return redirect(url_for("my_applications"))

    except Exception:

        if connection:
            connection.rollback()

        app.logger.exception("Job Application Error")

        flash("Unable to submit application.", "error")

        return redirect(url_for("jobs"))

    finally:

        if connection:
            connection.close()


# =====================================================
# APPLICANT: MY APPLICATIONS
# =====================================================

@app.route("/applicant/applications")
@applicant_required
def my_applications():

    connection = None

    try:

        connection = get_db_connection()

        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT
                    ap.application_id,
                    ap.application_date,
                    ap.status,
                    j.job_title,
                    j.location,
                    c.company_name
                FROM applications ap
                JOIN applicants a
                    ON a.applicant_id = ap.applicant_id
                JOIN jobs j
                    ON j.job_id = ap.job_id
                LEFT JOIN companies c
                    ON c.company_id = j.company_id
                WHERE a.user_id = %s
                ORDER BY ap.application_id DESC
            """, (session["user_id"],))

            rows = cursor.fetchall()

        return render_template(
            "my_applications.html",
            applications=rows
        )

    except Exception:

        app.logger.exception("My Applications Error")

        return "Unable to load applications.", 500

    finally:

        if connection:
            connection.close()


# =====================================================
# APPLICANT: MY INTERVIEWS
# =====================================================

@app.route("/applicant/interviews")
@applicant_required
def my_interviews():

    connection = None

    try:

        connection = get_db_connection()

        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT
                    i.interview_id,
                    i.interview_date,
                    i.interview_status,
                    i.remarks,
                    j.job_title,
                    c.company_name
                FROM interviews i
                JOIN applications ap
                    ON ap.application_id = i.application_id
                JOIN applicants a
                    ON a.applicant_id = ap.applicant_id
                JOIN jobs j
                    ON j.job_id = ap.job_id
                LEFT JOIN companies c
                    ON c.company_id = j.company_id
                WHERE a.user_id = %s
                ORDER BY i.interview_id DESC
            """, (session["user_id"],))

            rows = cursor.fetchall()

        return render_template(
            "my_interviews.html",
            interviews=rows
        )

    except Exception:

        app.logger.exception("My Interviews Error")

        return "Unable to load interviews.", 500

    finally:

        if connection:
            connection.close()


# =====================================================
# COMPANY: MY JOBS
# =====================================================

@app.route("/company/jobs")
@company_required
def company_jobs():

    connection = None

    try:

        connection = get_db_connection()

        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT company_id
                FROM companies
                WHERE user_id = %s
            """, (session["user_id"],))

            company = cursor.fetchone()

            if not company:
                abort(404)

            cursor.execute("""
                SELECT
                    j.job_id,
                    j.job_title,
                    j.job_type,
                    j.location,
                    j.salary,
                    j.posted_date,
                    j.application_deadline,
                    COUNT(ap.application_id) AS application_count
                FROM jobs j
                LEFT JOIN applications ap
                    ON ap.job_id = j.job_id
                WHERE j.company_id = %s
                GROUP BY j.job_id
                ORDER BY j.job_id DESC
            """, (company["company_id"],))

            rows = cursor.fetchall()

        return render_template(
            "company_jobs.html",
            jobs=rows
        )

    except Exception:

        app.logger.exception("Company Jobs Error")

        return "Unable to load company jobs.", 500

    finally:

        if connection:
            connection.close()


# =====================================================
# COMPANY: RECEIVED APPLICATIONS
# =====================================================

@app.route("/company/applications")
@company_required
def company_applications():

    connection = None

    try:

        connection = get_db_connection()

        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT company_id
                FROM companies
                WHERE user_id = %s
            """, (session["user_id"],))

            company = cursor.fetchone()

            if not company:
                abort(404)

            cursor.execute("""
                SELECT
                    ap.application_id,
                    ap.application_date,
                    ap.status,
                    a.full_name,
                    a.email,
                    a.phone,
                    j.job_title
                FROM applications ap
                JOIN applicants a
                    ON a.applicant_id = ap.applicant_id
                JOIN jobs j
                    ON j.job_id = ap.job_id
                WHERE j.company_id = %s
                ORDER BY ap.application_id DESC
            """, (company["company_id"],))

            rows = cursor.fetchall()

        return render_template(
            "company_applications.html",
            applications=rows
        )

    except Exception:

        app.logger.exception("Company Applications Error")

        return "Unable to load company applications.", 500

    finally:

        if connection:
            connection.close()


# =====================================================
# DATABASE TEST
# =====================================================

@app.route("/db-test")
@admin_required
def database_test():

    connection = None

    try:

        connection = get_db_connection()

        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT current_database() AS database_name
            """)

            result = cursor.fetchone()

        return jsonify({
            "status": "success",
            "database": result["database_name"]
        })

    except Exception:

        app.logger.exception("Database Test Error")

        return jsonify({
            "status": "error",
            "message": "Database connection failed."
        }), 500

    finally:

        if connection:
            connection.close()


# =====================================================
# ERROR HANDLERS
# =====================================================

@app.errorhandler(404)
def page_not_found(error):

    return """
        <h1>404 - Page Not Found</h1>
        <p>The requested page does not exist.</p>
        <a href="/">Return Home</a>
    """, 404


# =====================================================
# RUN APPLICATION
# =====================================================

if __name__ == "__main__":

    app.run(
        debug=os.getenv("FLASK_DEBUG", "1") == "1",
        host="127.0.0.1",
        port=5000
    )
