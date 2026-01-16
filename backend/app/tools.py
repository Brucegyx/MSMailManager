import asyncio
import imaplib
import smtplib
import email as py_email
from email.header import decode_header
from email.message import EmailMessage
from typing import Optional, List
from langchain_core.tools import tool

IMAP_HOST = "imap-mail.outlook.com"
IMAP_PORT = 993
SMTP_HOST = "smtp-mail.outlook.com"
SMTP_PORT = 587

def _parse_subject(raw):
    if not raw:
        return ""
    decoded = decode_header(raw)[0][0]
    return decoded.decode() if isinstance(decoded, bytes) else decoded

async def _run_in_thread(fn, *args, **kwargs):
    return await asyncio.to_thread(fn, *args, **kwargs)

@tool
async def list_emails(email: str, app_password: str, max_results: int = 20) -> str:
    """Fetch latest emails using IMAP"""
    def _sync_list():
        mail = imaplib.IMAP4_SSL(IMAP_HOST, IMAP_PORT)
        mail.login(email, app_password)
        mail.select("INBOX")
        status, data = mail.search(None, "ALL")
        if status != "OK":
            mail.logout()
            raise RuntimeError("IMAP search failed")
        ids = data[0].split()
        if not ids:
            mail.logout()
            return "No emails found."
        selected = ids[-max_results:]
        out = []
        for uid in reversed(selected):
            status, msg_data = mail.fetch(uid, "(RFC822)")
            if status != "OK":
                continue
            raw = msg_data[0][1]
            msg = py_email.message_from_bytes(raw)
            subject = _parse_subject(msg.get("Subject"))
            sender = msg.get("From")
            date = msg.get("Date")
            out.append(f"Subject: {subject}\nFrom: {sender}\nDate: {date}\n---")
        mail.logout()
        return "\n".join(out) if out else "No emails found."
    try:
        return await _run_in_thread(_sync_list)
    except Exception as e:
        return f"Error fetching emails: {str(e)}"

@tool
async def read_email(email: str, app_password: str, email_uid: str) -> str:
    """Read a specific email by UID (use UID string returned by list)"""
    def _sync_read():
        mail = imaplib.IMAP4_SSL(IMAP_HOST, IMAP_PORT)
        mail.login(email, app_password)
        mail.select("INBOX")
        status, msg_data = mail.fetch(email_uid, "(RFC822)")
        if status != "OK":
            mail.logout()
            return f"Failed to fetch email {email_uid}"
        raw = msg_data[0][1]
        msg = py_email.message_from_bytes(raw)
        subject = _parse_subject(msg.get("Subject"))
        sender = msg.get("From")
        date = msg.get("Date")
        body = ""
        if msg.is_multipart():
            for part in msg.walk():
                ctype = part.get_content_type()
                disp = str(part.get("Content-Disposition"))
                if ctype == "text/plain" and "attachment" not in disp:
                    body = part.get_payload(decode=True).decode(errors="ignore")
                    break
        else:
            body = msg.get_payload(decode=True).decode(errors="ignore")
        mail.logout()
        return f"Subject: {subject}\nFrom: {sender}\nDate: {date}\n\n{body}"
    try:
        return await _run_in_thread(_sync_read)
    except Exception as e:
        return f"Error reading email: {str(e)}"

@tool
async def send_email(email: str, app_password: str, to: str, subject: str, body: str, cc: Optional[str] = None) -> str:
    """Send email using SMTP"""
    def _sync_send():
        msg = EmailMessage()
        msg["From"] = email
        msg["To"] = to
        if cc:
            msg["Cc"] = cc
        msg["Subject"] = subject
        msg.set_content(body)
        server = smtplib.SMTP(SMTP_HOST, SMTP_PORT)
        server.starttls()
        server.login(email, app_password)
        server.send_message(msg)
        server.quit()
        return "Email sent."
    try:
        return await _run_in_thread(_sync_send)
    except Exception as e:
        return f"Error sending email: {str(e)}"

@tool
async def delete_email(email: str, app_password: str, email_uid: str) -> str:
    """Delete a specific email by UID"""
    def _sync_delete():
        mail = imaplib.IMAP4_SSL(IMAP_HOST, IMAP_PORT)
        mail.login(email, app_password)
        mail.select("INBOX")
        mail.store(email_uid, "+FLAGS", "\\Deleted")
        mail.expunge()
        mail.logout()
        return "Email deleted."
    try:
        return await _run_in_thread(_sync_delete)
    except Exception as e:
        return f"Error deleting email: {str(e)}"

@tool
async def mark_as_read(email: str, app_password: str, email_uid: str, is_read: bool = True) -> str:
    """Mark email as read or unread"""
    def _sync_mark():
        mail = imaplib.IMAP4_SSL(IMAP_HOST, IMAP_PORT)
        mail.login(email, app_password)
        mail.select("INBOX")
        if is_read:
            mail.store(email_uid, "+FLAGS", "\\Seen")
        else:
            mail.store(email_uid, "-FLAGS", "\\Seen")
        mail.logout()
        return "Marked." 
    try:
        return await _run_in_thread(_sync_mark)
    except Exception as e:
        return f"Error marking email: {str(e)}"

@tool
async def search_emails(email: str, app_password: str, query: str, top: int = 10) -> str:
    """Simple subject/sender search"""
    def _sync_search():
        mail = imaplib.IMAP4_SSL(IMAP_HOST, IMAP_PORT)
        mail.login(email, app_password)
        mail.select("INBOX")
        # Basic search by SUBJECT or FROM
        status, data = mail.search(None, f'(OR SUBJECT "{query}" FROM "{query}")')
        if status != "OK":
            mail.logout()
            return "Search failed."
        ids = data[0].split()
        ids = ids[-top:]
        out = []
        for uid in reversed(ids):
            status, msg_data = mail.fetch(uid, "(RFC822)")
            if status != "OK":
                continue
            raw = msg_data[0][1]
            msg = py_email.message_from_bytes(raw)
            subject = _parse_subject(msg.get("Subject"))
            sender = msg.get("From")
            date = msg.get("Date")
            out.append(f"UID:{uid.decode() if isinstance(uid, bytes) else uid} Subject: {subject} From: {sender} Date: {date}")
        mail.logout()
        return "\n".join(out) if out else "No results."
    try:
        return await _run_in_thread(_sync_search)
    except Exception as e:
        return f"Error searching emails: {str(e)}"

def get_all_tools():
    return [
        list_emails,
        read_email,
        send_email,
        delete_email,
        mark_as_read,
        search_emails
    ]
