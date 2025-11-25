import email
from imaplib import IMAP4_SSL

host = "imap.gmail.com"
port = 993
username = "megaegor321@gmail.com"
password = "vsyg duzj mhju nyuz"

with IMAP4_SSL(host, port) as M:
    rc, resp = M.login(username, password)

    M.select(mailbox='INBOX', readonly=False)

    typ, data = M.search(None, "UNSEEN")

    for num in data[0].split():
        typ, data = M.fetch(num, "(RFC822)")
        raw_email = data[0][1]
        message = email.message_from_bytes(raw_email)

        date = message['Date']
        email_from = message["Return-path"]
        text = message.get_payload()

        print(f"Дата: {date}")
        print(f"От кого: {email_from}")
        # print(f"Содержимое письма: {text}")
