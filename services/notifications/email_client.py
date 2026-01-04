import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

from settings import get_settings

settings = get_settings()


class EmailClient:
    def __init__(self):
        self.host = settings.smtp_host
        self.port = settings.smtp_port
        self.username = settings.smtp_username
        self.password = settings.smtp_password
        self.from_email = settings.email_from

    def send(
        self,
        *,
        to_email: str,
        subject: str,
        body: str,
    ) -> None:
        msg = MIMEMultipart()
        msg["From"] = self.from_email
        msg["To"] = to_email
        msg["Subject"] = subject

        msg.attach(MIMEText(body, "plain"))

        with smtplib.SMTP(self.host, self.port) as server:
            server.starttls()
            server.login(self.username, self.password)
            server.send_message(msg)
