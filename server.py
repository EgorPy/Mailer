from email.message import EmailMessage
from smtplib import SMTP_SSL
import configparser
import socket
import json


def send_email(email_address: str, message: str):
    global users, ADMIN_EMAIL, SMTP_HOST, SMTP_PORT, ADMIN_EMAIL, ADMIN_PASSWORD

    msg = EmailMessage()
    msg["Subject"] = f"[Ticket #{len(users)}] Mailer"
    msg["From"] = email_address
    msg["To"] = ADMIN_EMAIL
    msg.set_content(message)

    print(f"Sending email from {email_address} to {ADMIN_EMAIL}")
    with SMTP_SSL(host=SMTP_HOST, port=SMTP_PORT) as smtp:
        smtp.login(ADMIN_EMAIL, ADMIN_PASSWORD)
        smtp.send_message(msg)


config = configparser.ConfigParser()

users = []

try:
    config.read('config.ini')
except configparser.Error as e:
    print(f"Error reading config file: {e}")
    exit()

try:
    ADMIN_EMAIL = config["EMAIL"]["ADMIN_EMAIL"]
    ADMIN_PASSWORD = config["EMAIL"]["ADMIN_PASSWORD"]
    HOST = config["EMAIL"]["HOST"]
    PORT = int(config["EMAIL"]["PORT"])
    IMAP_HOST = config["EMAIL"]["IMAP_HOST"]
    IMAP_PORT = int(config["EMAIL"]["IMAP_PORT"])
    SMTP_HOST = config["EMAIL"]["SMTP_HOST"]
    SMTP_PORT = int(config["EMAIL"]["SMTP_PORT"])
    PERIOD_CHECK = config["EMAIL"]["PERIOD_CHECK"]
except KeyError as e:
    print(f"Missing configuration key: {e}")
    exit()

print("Сервер запущен...")
with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    print(HOST, PORT)
    s.bind((HOST, PORT))
    s.listen(1)

    while True:
        conn, addr = s.accept()

        if addr[0] not in users:
            users.append(addr[0])

        with conn:
            print(f'Соединение установлено: {addr}')
            print(users)
            data: dict = json.loads(conn.recv(1024).decode())
            print(f"Client data: {data}")

            try:
                email = data["email"]
                message = data["message"]

                print(f"{email=}")
                print(f"{message=}")

                conn.send(f'Sending email from {email} to {ADMIN_EMAIL}'.encode())

                send_email(email, message)
            except Exception as e:
                conn.send(f"Exception: {e}".encode())
