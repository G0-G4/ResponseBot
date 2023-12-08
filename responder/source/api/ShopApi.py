import requests

from source.Comments import Comment


class ShopApi:

    def __init__(self, cookies, sleep) -> None:
        self.cookies = cookies
        self.sleep = sleep
        self.session = requests.Session()
        for cookie in cookies:
            self.session.cookies.set(cookie['name'], cookie['value'])

    def comments() -> Comment:
        ...