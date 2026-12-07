"""Emails the summary written by daily-digest.mjs through Gmail SMTP.

Environment (GitHub Actions secrets):
  GMAIL_USER          Gmail address that sends the email
  GMAIL_APP_PASSWORD  16-character Google app password for that address
  NOTIFY_EMAIL        recipient (defaults to GMAIL_USER)
"""
import os
import smtplib
from email.message import EmailMessage

user = os.environ["GMAIL_USER"].strip()
password = os.environ["GMAIL_APP_PASSWORD"].replace(" ", "").strip()
recipient = os.environ.get("NOTIFY_EMAIL", "").strip() or user

message = EmailMessage()
message["Subject"] = open("digest-title.txt", encoding="utf-8").read()
message["From"] = f"hector-loop.github.io <{user}>"
message["To"] = recipient
message.set_content(open("digest-body.txt", encoding="utf-8").read())

with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
    server.login(user, password)
    server.send_message(message)
print("Email sent")
