import base64
import os
from email.message import EmailMessage
from dotenv import load_dotenv
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from app.schema.email_schema import email_schema

load_dotenv()

SCOPES = ["https://www.googleapis.com/auth/gmail.send"]
TOKEN_URI = "https://oauth2.googleapis.com/token"


def email_service(mail: email_schema):
    try:
        client_id = os.getenv("GMAIL_CLIENT_ID")
        client_secret = os.getenv("GMAIL_CLIENT_SECRET")
        refresh_token = os.getenv("GMAIL_REFRESH_TOKEN")

        if not all([client_id, client_secret, refresh_token]):
            raise ValueError("Missing Gmail OAuth credentials in .env")

        creds = Credentials(
            token=None,
            refresh_token=refresh_token,
            token_uri=TOKEN_URI,
            client_id=client_id,
            client_secret=client_secret,
            scopes=SCOPES,
        )
        creds.refresh(Request())

        service = build("gmail", "v1", credentials=creds)

        message = EmailMessage()
        message["To"] = mail.to
        message["Subject"] = mail.title
        message.set_content(mail.description, subtype="html")

        raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode("utf-8")
        sent = (
            service.users()
            .messages()
            .send(userId="me", body={"raw": raw_message})
            .execute()
        )

        return {
            "success": True,
            "message": f"Email sent to {mail.to}",
            "message_id": sent.get("id"),
        }

    except HttpError as e:
        print(f"Gmail API error: {e}")
        return {
            "success": False,
            "message": f"Gmail API error: {str(e)}",
        }
    except Exception as e:
        print(f"Error sending email: {type(e).__name__}: {e}")
        return {
            "success": False,
            "message": f"Error sending email: {str(e)}",
        }