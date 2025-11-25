from email.header import decode_header
from imaplib import IMAP4_SSL, IMAP4
from email.utils import parseaddr
import configparser
import email


def extract_email_from_header(header_value):
    """ Extracts only email address from header "From" """

    if not header_value:
        return ""

    decoded_header = decode_header(header_value)
    decoded_str = ""
    for part, encoding in decoded_header:
        if isinstance(part, bytes):
            charset = encoding or 'utf-8'
            decoded_str += part.decode(charset)
        else:
            decoded_str += part

    name, email_addr = parseaddr(decoded_str)
    return email_addr if email_addr else decoded_str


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

emails = []

try:
    with IMAP4_SSL(IMAP_HOST, IMAP_PORT) as mailbox:
        rc, resp = mailbox.login(ADMIN_EMAIL, ADMIN_PASSWORD)

        mailbox.select(mailbox='INBOX', readonly=False)

        # typ, data = mailbox.search(None, "SEEN UID {last_uid}:*")
        typ, data = mailbox.search(None, "SEEN")

        for num in data[0].split():
            typ, data = mailbox.fetch(num, "(RFC822)")
            t = data[0][0].decode()
            uid = data[0][0][0:t.find(' ')].decode()
            raw_email = data[0][1]

            print(f"Email {uid}")

            message = email.message_from_bytes(raw_email)

            date = message['Date']
            email_from = extract_email_from_header(message["From"])
            subject = decode_header(message["Subject"])[0][0]
            # if isinstance(email_from, bytes):
            #     email_from = email_from.decode()
            if isinstance(subject, bytes):
                subject = subject.decode()
            text = message.get_payload()

            print(f"Дата: {date}")
            print(f"От кого: {email_from}")
            print(f"Тема: {subject}")

            emails.append(email_from)
            # print(f"Содержимое письма: {text}")
except (KeyboardInterrupt, IMAP4.abort):
    with open("emails.txt", "a", encoding="utf-8") as file:
        for email in emails:
            file.write(str(email) + "\n")
