import os
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail

SENDGRID_API_KEY = os.getenv("SENDGRID_API_KEY")

def send_email(to_email: str, subject: str, html_content: str):
    if not SENDGRID_API_KEY:
        print(f"WARNING: SENDGRID_API_KEY missing. Email not sent to {to_email}")
        return

    message = Mail(
        from_email="matrix@securereader.com", 
        to_emails=to_email,
        subject=subject,
        html_content=html_content
    )
    
    try:
        sg = SendGridAPIClient(SENDGRID_API_KEY)
        response = sg.send(message)
        print(f"Email sent to {to_email}. Status: {response.status_code}")
    except Exception as e:
        print(f"Failed to send email: {str(e)}")