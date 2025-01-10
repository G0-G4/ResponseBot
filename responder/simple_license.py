import base64
import hashlib
import logging
import time
from datetime import datetime

import requests
from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

logger = logging.getLogger(__name__)

SALT = '_adsdngjakngUY&Yqr7qskangj'
DAYS = 24 * 60 * 60
MINUTES = 60


def get_current_timestamp():
    data = requests.get('https://timeapi.io/api/time/current/zone?timeZone=GMT').json()
    return time.mktime(datetime.strptime(data['dateTime'][:-1], '%Y-%m-%dT%H:%M:%S.%f').timetuple())


def get_fernet(password: str):
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=SALT.encode('utf-8'),
        iterations=480000)
    key = base64.urlsafe_b64encode(kdf.derive(password.encode('utf-8')))
    return Fernet(key)


def generate_license(email: str):
    email += SALT
    return hashlib.md5(email.encode()).hexdigest()


def generate_expiring_license(email: str, n: int, type: int):
    f = get_fernet(email + SALT)
    current = get_current_timestamp()
    expiration_timestamp = str(current + n * type)
    message = email + '-' + expiration_timestamp
    license = f.encrypt(message.encode('utf-8'))
    return license.decode('utf-8')


def check_license(email: str, key: str):
    hash = generate_license(email)
    if (hash == key):
        return True
    return False


def check_expiring_license(email: str, license: str, current: int):
    try:
        info_email, timestamp = get_mail_time(email, license)
        if info_email == email and current <= int(float(timestamp)):
            return True
    except InvalidToken:
        logging.warning('ключ или почта не верна')
    return False


def get_mail_time(email: str, license: str):
    f = get_fernet(email + SALT)
    info = f.decrypt(license.encode('utf-8')).decode('utf-8')
    return info.split('-')


def get_time_left(email: str, license: str, current: int, type: int = DAYS):
    try:
        _, timestamp = get_mail_time(email, license)
        return int((int(float(timestamp)) - current) / type)
    except InvalidToken:
        logging.warning('ключ или почта не верна')
    return 0


if __name__ == '__main__':
    check = input('c for check g for generate >> ')
    mail = input('email >> ')
    current = int(get_current_timestamp())
    if check == 'g':
        days = int(input('days >> '))
        license = generate_expiring_license(mail, days, DAYS)
        print(license)
    else:
        license = input('key >> ')

    info = check_expiring_license(mail, license, current)
    print(info)
    print(get_time_left(mail, license, current, DAYS))
