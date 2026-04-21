import smtplib
from email.mime.text import MIMEText
from app.core.config import SECRET_KEY, ALGORITHM


SMTP_HOST = "sandbox.smtp.mailtrap.io"
SMTP_PORT = 587
SMTP_USER = "053f73d9300660"
SMTP_PASS = "fe659caa354589"   

def send_email(to: str, subject: str, body: str):
    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = "noreply@smartfinbank.com"
    msg["To"] = to

    with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
        server.starttls()
        server.login(SMTP_USER, SMTP_PASS)
        server.sendmail(msg["From"], [to], msg.as_string())
