import configparser
import socket
import json

config = configparser.ConfigParser()

try:
    config.read('config.ini')
except configparser.Error as e:
    print(f"Error reading config file: {e}")
    exit()

try:
    HOST = config["EMAIL"]["HOST"]
    PORT = int(config["EMAIL"]["PORT"])
except KeyError as e:
    print(f"Missing configuration key: {e}")
    exit()

socket.setdefaulttimeout(10)

email = "user@gmail.com"
message = "Hello, world!"

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    s.connect((HOST, PORT))

    d = {
        "email": email,
        "message": message
    }

    j = json.dumps(d)

    s.sendall(j.encode())
    data = s.recv(1024)

print('Server data: ', data.decode())
