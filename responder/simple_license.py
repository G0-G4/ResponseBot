import hashlib

SALT = '_adsdngjakngUY&Yqr7qskangj'

def generate_license(email: str):
    email += SALT
    return hashlib.md5(email.encode()).hexdigest()

def check_license(email: str, key: str):
    hash = generate_license(email)
    if(hash == key):
        return True
    return False


if __name__ == '__main__':
    mail = input('email >> ')
    print(generate_license(mail))
