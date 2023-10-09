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
    print(generate_license('redacted@example.invalid'))
    print(check_license('redacted@example.invalid', '9e5ce16ccf01b08bfee7e3dec03e5553'))