"""
NOVA Email Sender Module
Sends emails via Gmail SMTP.
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from config import Config


class EmailSender:
    """Sends emails using Gmail SMTP with App Password."""

    def __init__(self):
        self.email = Config.EMAIL_ADDRESS
        self.password = Config.EMAIL_APP_PASSWORD
        self.smtp_server = Config.SMTP_SERVER
        self.smtp_port = Config.SMTP_PORT

    def send(self, to: str, subject: str, body: str) -> dict:
        """Send an email via Gmail SMTP."""
        if not self.email or not self.password:
            return {
                "status": "error",
                "error": "Email not configured. Please set EMAIL_ADDRESS and EMAIL_APP_PASSWORD in .env file.",
            }

        if not to:
            return {"status": "error", "error": "No recipient email address provided."}

        try:
            msg = MIMEMultipart()
            msg["From"] = self.email
            msg["To"] = to
            msg["Subject"] = subject

            # Create HTML email body
            html_body = f"""
            <html>
            <body style="font-family: Arial, sans-serif; padding: 20px;">
                <h2 style="color: #333;">{subject}</h2>
                <p style="color: #555; font-size: 16px; line-height: 1.6;">{body}</p>
                <hr style="border: 1px solid #eee; margin-top: 30px;">
                <p style="color: #999; font-size: 12px;">Sent via NOVA AI Assistant</p>
            </body>
            </html>
            """
            msg.attach(MIMEText(html_body, "html"))

            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()
            server.login(self.email, self.password)
            server.sendmail(self.email, to, msg.as_string())
            server.quit()

            return {
                "status": "success",
                "data": {"to": to, "subject": subject, "sent": True},
            }

        except smtplib.SMTPAuthenticationError:
            return {
                "status": "error",
                "error": "Email authentication failed. Check your App Password.",
            }
        except Exception as e:
            return {"status": "error", "error": f"Failed to send email: {str(e)}"}
