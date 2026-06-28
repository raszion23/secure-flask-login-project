# Secure Flask Login Project

A school project built with Flask that demonstrates a secure web application workflow with account registration, login, password reset, protected routes, hashed passwords, login-attempt logging, and a common-password check.

The sample site is Dragon Ball themed, but the core focus of the project is authentication, session handling, form validation, and basic secure web application practices.

## Features

- User registration with username and password validation
- Password hashing with Passlib
- Login and logout flow with Flask-Login
- Password reset for authenticated users
- Protected pages that require an active session
- SQLite database storage through Flask-SQLAlchemy
- Common-password list check
- Error logging for invalid login attempts

## Tech Stack

- Python
- Flask
- Flask-Login
- Flask-SQLAlchemy
- WTForms
- Passlib
- SQLite
- HTML/CSS

## Getting Started

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the application:

```bash
python app.py
```

Open the app at:

```text
http://127.0.0.1:8080
```

The app creates the local SQLite database automatically the first time it runs.

## Configuration

For local development, the project includes a development fallback secret key. For a real deployment, set a secret key before starting the app:

```bash
SECRET_KEY="replace-this-with-a-random-secret" python app.py
```

You can also set `DATABASE_URL` to use a different database location.

## Notes

This project was created as coursework for a secure web applications class and is shared as a portfolio example.
