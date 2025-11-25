from email.header import decode_header
from imaplib import IMAP4_SSL
import configparser
import email

config = configparser.ConfigParser()

try:
    config.read('config.ini')
except configparser.Error as e:
    print(f"Error reading config file: {e}")
    exit()

try:
    IMAP_HOST = config["EMAIL"]["IMAP_HOST"]
    IMAP_PORT = int(config["EMAIL"]["IMAP_PORT"])
    ADMIN_EMAIL = config["EMAIL"]["ADMIN_EMAIL"]
    ADMIN_PASSWORD = config["EMAIL"]["ADMIN_PASSWORD"]
except KeyError as e:
    print(f"Missing configuration key: {e}")
    exit()

with IMAP4_SSL(IMAP_HOST, IMAP_PORT) as mailbox:
    rc, resp = mailbox.login(ADMIN_EMAIL, ADMIN_PASSWORD)

    mailbox.select(mailbox='INBOX', readonly=False)

    typ, data = mailbox.search(None, "UNSEEN")

    for num in data[0].split():
        typ, data = mailbox.fetch(num, "(RFC822)")
        raw_email = data[0][1]
        message = email.message_from_bytes(raw_email)

        date = message['Date']
        email_from = message["From"]
        subject = decode_header(message["Subject"])[0][0]
        if isinstance(subject, bytes):
            subject = subject.decode()
        text = message.get_payload()

        print(f"Дата: {date}")
        print(f"От кого: {email_from}")
        print(f"Тема: {subject}")
        # print(f"Содержимое письма: {text}")
