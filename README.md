# Job Recruitment Management System

A web-based recruitment platform developed using
Python Flask and PostgreSQL.

## Project Overview

The Job Recruitment Management System connects
job applicants, companies, and administrators
through a single platform.

## User Roles

1. Admin
   - Manage applicants
   - Manage companies
   - Manage applications
   - Manage interviews
   - Manage skills

2. Applicant
   - Register and login
   - View available jobs
   - Apply for jobs
   - View applications
   - View interviews

3. Company
   - Register and login
   - Manage company job listings
   - View job applications

## Technologies Used

- Frontend: HTML, CSS, JavaScript
- Backend: Python Flask
- Database: PostgreSQL
- Database Connector: Psycopg

## Database Tables

The project uses 12 database tables:

1. users
2. applicants
3. applicant_skills
4. companies
5. jobs
6. applications
7. interviews
8. skills
9. departments
10. education
11. experience
12. notifications

## Installation

1. Clone the repository.
2. Create a Python virtual environment.
3. Install dependencies:

   pip install -r requirements.txt

4. Create a PostgreSQL database.
5. Configure your environment variables in `.env`.
6. Run the application:

   python app.py

7. Open in your browser:

   http://127.0.0.1:5000/

## Security

- Database credentials are stored in environment variables.
- The `.env` file is excluded from Git.
- Passwords are stored using password hashing.

## Developer

Muhammad Shehrooz Nawaz