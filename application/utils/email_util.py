import logging
import smtplib
from threading import Thread
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from application.conf.config import get_config

CONFIG = get_config()

def send_email(email: str, password: str) -> None:
    """
    Sends the user's password to their email using Gmail SMTP.
    """
    try:
        sender_email: str = CONFIG.SMTP_EMAIL
        app_password: str = CONFIG.SMTP_APP_PASSWORD

        subject: str = "Welcome! Your Login Credentials"
        body: str = f"""
        Hi,

        Your account has been created successfully.
        Here are your login details:

        Email: {email}
        Password: {password}

        Please change your password after first login.
        
        Regards,
        Admin
        """

        msg: MIMEMultipart = MIMEMultipart()
        msg["From"] = sender_email
        msg["To"] = email
        msg["Subject"] = subject
        msg.attach(MIMEText(body, "plain"))

        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.starttls()
            server.login(sender_email, app_password)
            server.send_message(msg)

        logging.info(f" Email sent successfully to {email}")

    except Exception as e:
        logging.error(f" Failed to send email to {email}: {e}")


def send_email_in_background(email: str, password: str) -> None:
    """
    Runs send_email() in a background thread to avoid blocking the main Flask thread.
    """
    thread = Thread(target=send_email, args=(email, password))
    thread.daemon = True
    thread.start()
