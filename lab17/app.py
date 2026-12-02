from flask import Flask, render_template, request, redirect, url_for, session, flash
import mysql. connector
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
app = Flask(__name__)

@app.route('/')
def home():
    return redirect(url_for('login'))
@app.route('/login')
def login():
    return render_template("login.html")
@app.route('/signup')
def signup():
    return render_template("signup.html")
if __name__ == "__main__":
    app.run(debug=True)
