"""
|__filename__ = "app.py"
|__coursename__ = "SDEV 300 6380 - Building Secure Web Applications (2198)"
|__author__ = "Anthony Francis"
|__copyright__ = "None"
|__credits__ = ["Anthony Francis"]
|__license__ = "GPL"
| __version__ = "1.0.0"
| __maintainer__ = "Anthony Francis"
| __email__ = "56187194+raszion23@users.noreply.github.com"
| __status__ = "Test"

Will be hosted off URL for http://localhost:8080/login)
"""
import datetime
import functools
import logging
import os
from pathlib import Path

import flask
from flask import Flask, render_template, request, flash, url_for, session
from flask_login import LoginManager, UserMixin, login_user, logout_user
from flask_sqlalchemy import SQLAlchemy
from passlib.hash import sha256_crypt
from werkzeug.utils import redirect
from wtforms import Form, StringField, PasswordField, validators

# Flask Object
APP = Flask(__name__, static_url_path="/static")
BASE_DIR = Path(__file__).resolve().parent
APP.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get(
    'DATABASE_URL',
    f"sqlite:///{BASE_DIR / 'database.db'}"
)
APP.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
APP.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-me')

# SQL Database
db = SQLAlchemy(APP)

# Login Manager Config
login_manager = LoginManager()
login_manager.init_app(APP)
login_manager.login_view = 'login'

# Logging
logger = logging.getLogger(__name__)
file_handler = logging.FileHandler('static/texts/log.log')
file_handler.setLevel(logging.ERROR)
formatter = logging.Formatter('%(asctime)s %(message)s')
file_handler.setFormatter(formatter)
logger.addHandler(file_handler)


class User(UserMixin, db.Model):
    """
    Create a User object for the database
    """
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(30), unique=True)
    password = db.Column(db.String(80))


class RegistrationForm(Form):
    """
    Create a Registration Form object
    """
    username = StringField('Username',
                           [validators.DataRequired(),
                            validators.Length(min=8, max=25)])
    password = PasswordField('New Password',
                             [validators.DataRequired(),
                              validators.Length(min=12),
                              validators.EqualTo('confirm', message='Password must match')
                              ])
    confirm = PasswordField("Repeat Password")


class LoginForm(Form):
    """
    Create a Login Form object
    """
    username = StringField('Username',
                           [validators.DataRequired()])
    password = PasswordField('Password',
                             [validators.DataRequired()])


class ResetPasswordForm(Form):
    """
    Create a Reset Password Form Object
    """
    old_password = PasswordField("Old Password",
                                 [validators.DataRequired()])
    new_password = PasswordField('New Password',
                                 [validators.DataRequired(),
                                  validators.Length(min=12),
                                  validators.EqualTo('confirm', message='Password must match')
                                  ])
    confirm = PasswordField("Repeat Password")


@login_manager.user_loader
def load_user(user_id):
    """
    Reload the User object from the user ID stored in the session
    :param user_id: user_id
    :return: Corresponding user object
    """
    return User.query.get(int(user_id))


@APP.route('/')
def home():
    """
    Redirect visitors to the login page.
    """
    return redirect(url_for('login'))


def login_required(function):
    """
    Prompt user to login
    """
    @functools.wraps(function)
    def wrap(*args, **kwargs):
        if session.get('username') is None or session.get('logged_in') is None:
            flash("You need to login first")
            return redirect(url_for('login'))

        return function(*args, **kwargs)

    return wrap


@APP.route('/login', methods=['GET', 'POST'])
def login():
    """
    Log user into session
    :return: Redirect to main.html if login is successful
    """
    form = LoginForm(request.form)
    ip_address = flask.request.remote_addr

    if request.method == 'POST' and form.validate():
        user = User.query.filter_by(username=form.username.data).first()
        if user is not None:
            if sha256_crypt.verify(form.password.data, user.password) is True:
                login_user(user)
                session['username'] = user.username
                session['logged_in'] = True
                return redirect(url_for('main'))

        logger.error("Invalid login attempt; %s", ip_address)
        flash("Invalid username or password")
        return redirect(url_for('login'))

    return render_template('login.html', form=form)


@APP.route('/register', methods=['GET', 'POST'])
def register():
    """
    Prompt user to register
    :return: Redirect user to login.html if successful
    """
    form = RegistrationForm(request.form)
    if request.method == 'POST' and form.validate():
        user = User.query.filter_by(username=form.username.data).first()
        if not user:
            if check_password(form.password.data):
                hash_password = sha256_crypt.hash(form.password.data)
                new_user = User(username=form.username.data, password=hash_password)
                db.session.add(new_user)
                db.session.commit()
                flash("New user has been created")
                return redirect(url_for('login'))

            flash("Password is too common")
            return redirect(url_for('register'))

        flash("Username is taken")
        return redirect(url_for('register'))

    return render_template('register.html', form=form)


@APP.route('/resetpassword', methods=['GET', 'POST'])
@login_required
def reset_password():
    """
    Allow user to reset password
    :return:
    """
    form = ResetPasswordForm(request.form)
    if request.method == 'POST' and form.validate():
        user = User.query.filter_by(username=session['username']).one()
        if user:
            if sha256_crypt.verify(form.old_password.data, user.password):
                hash_pass = sha256_crypt.hash(form.new_password.data)
                user.password = hash_pass
                db.session.commit()
                flash("Password has been updated")
                return redirect(url_for('login'))

        flash("Password is invalid")
        return redirect(url_for('reset_password'))

    return render_template('resetpassword.html', form=form)


@APP.route('/index')
@login_required
def main():
    """
    Renders the index.html with text from intro.txt file and date
    :return: Rendered index.html
    """
    log_in = False

    if 'username' in session:
        log_in = True

    with APP.open_resource('static/texts/intro.txt') as file:
        contents = file.read().decode('utf-8')
    time_stamp = current_date()
    return render_template('index.html', content=contents, date=time_stamp, login=log_in)


@APP.route('/goku')
@login_required
def goku():
    """
    Renders the goku.html with text from goku.txt file and date
    :return: Rendered goku.html
    """
    with APP.open_resource('static/texts/goku.txt') as file:
        contents = file.read().decode('utf-8')
    time_stamp = current_date()
    return render_template('goku.html', content=contents, date=time_stamp)


@APP.route('/broly')
@login_required
def broly():
    """
    Renders the broly.html with text from broly.txt file and date
    :return: Rendered broly.html
    """
    with APP.open_resource('static/texts/broly.txt') as file:
        contents = file.read().decode('utf-8')
    time_stamp = current_date()
    return render_template('broly.html', content=contents, date=time_stamp)


@APP.route('/vegeta')
@login_required
def vegeta():
    """
    Renders the vegeta.html with text from vegeta.txt file and date
    :return: Rendered vegeta.html
    """
    with APP.open_resource('static/texts/vegeta.txt') as file:
        contents = file.read().decode('utf-8')
    time_stamp = current_date()
    return render_template('vegeta.html', content=contents, date=time_stamp)


@APP.route("/logout", methods=['GET', 'POST'])
@login_required
def logout():
    """
    Log user out of session
    :return: Redirect to login.html
    """
    logout_user()
    flash('You have been logged out!')
    return redirect(url_for('login'))


def check_password(password):
    """
    Check user's password against a list of common password.
    :param password: User's password
    """
    valid = True
    with open('static/texts/CommonPassword.txt', 'r', encoding='utf-8') as file:
        common_passwords = file.read()
        if password in common_passwords:
            valid = False
            return valid
    return valid


def current_date():
    """
    Creates current date and time string
    :return: Date and time string
    """
    now = datetime.datetime.now()
    time_stamp = now.strftime("%b %d, %Y %H:%M")
    return time_stamp


def initialize_database():
    """
    Create local database tables when running the project for the first time.
    """
    with APP.app_context():
        db.create_all()


if __name__ == '__main__':
    initialize_database()
    APP.run(host='127.0.0.1', port=8080, debug=True)
