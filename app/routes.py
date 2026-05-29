from flask import Blueprint, render_template, request, redirect, url_for, flash
from app import mail
from flask_mail import Message
import os
import re

main = Blueprint('main', __name__)

@main.route('/')
def home():
    return render_template('index.html')

@main.route('/contact', methods=['POST'])
def contact():
    name = request.form.get('name')
    email = request.form.get('email')
    message = request.form.get('message')

    if not name or not email or not message:
        flash("Please fill out all fields.", "error")
        return redirect(url_for('main.home'))

    # Basic email validation
    if not re.match(r'^[^@]+@[^@]+\.[^@]+$', email):
        flash("Invalid email format.", "error")
        return redirect(url_for('main.home'))

    msg = Message(
        subject=f"New inquiry from {name}",
        sender=os.getenv('MAIL_USERNAME'),
        recipients=[os.getenv('MAIL_RECEIVER', os.getenv('MAIL_USERNAME'))],
        body=f"Name: {name}\nEmail: {email}\n\n{message}"
    )

    try:
        mail.send(msg)
        flash("Your message has been sent successfully!", "success")
    except Exception as e:
        flash("Failed to send message. Please try again.", "error")
        from app import app
        app.logger.error(f"Mail send error: {e}")

    return redirect(url_for('main.home'))
