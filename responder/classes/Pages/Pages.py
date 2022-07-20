from selenium import webdriver
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.by import By
import pickle

from .Constants import *

class Page:
    
    def __init__(self, url, driver_path, driver):
        self.url = url
        if driver == 'Firefox':
            self.driver = webdriver.Firefox(executable_path=driver_path)
        elif driver == 'Chrome':
            self.driver = webdriver.Chrome(executable_path=driver_path)
        self.wait = WebDriverWait(self.driver, 20)

    def close(self):
        self.driver.close()

    def add_cookies(self, cookies_path):
        cookies = pickle.load(open(cookies_path, "rb"))
        for cookie in cookies:
            self.driver.add_cookie(cookie)
    
    def log_in(self):
        self.driver.get(self.url)
    
    def save_cookies(self, cookies_path):
        pickle.dump(self.driver.get_cookies() , open(cookies_path,"wb"))

    def authorize(self, cookies_path):
        self.driver.get(self.url)
        self.add_cookies(cookies_path)
        # input(">>>")
        # pickle.dump(self.driver.get_cookies() , open("cookies.pkl","wb"))

    def check_page(self):
        ...

    def get_stars(self):
        ...

    def get_input_fields(self):
        ...

    def get_next_button(self):
        ...

    def implicitly_wait(self, seconds):
        self.driver.implicitly_wait(seconds)

    def get_comments(self):
        ...
    
    def get_articles(self):
        ...

    def get_not_answered_number(self):
        ...

    def refresh(self):
        self.driver.refresh()


class WbPage(Page):

    def __init__(self, url, driver_path, driver):
        super().__init__(url, driver_path, driver)

    def check_page(self):
        return bool(self.driver.find_elements(By.XPATH, TITLE_X))
    
    def get_stars(self):
        articles = self.driver.find_elements(By.CLASS_NAME,
            ARTICLE_CONTAINER_CLASS_NAME)
        stars = []
        for article in articles:
            s = article.find_elements(By.XPATH, ACTIVE_STAR_X)
            stars.append(len(s))
        return stars

    def get_input_fields(self):
        input_fields = self.driver.find_elements(By.TAG_NAME, TEXTAREA_TAG)
        return input_fields

    def get_open_buttons(self):
        open_buttons = self.driver.find_elements(By.CLASS_NAME,
            OPEN_BUTTON_CLASS_NAME)
        return open_buttons

    def get_submit_buttons(self):
        submit_buttons = self.driver.find_elements(By.XPATH,
            SUBMIT_BUTTON_X)
        return submit_buttons

    def get_next_button(self):
        next_button = self.driver.find_elements(By.XPATH, NEXT_BUTTON_X)
        return next_button[0] if next_button else None

    def get_comments(self):
        comments = self.driver.find_elements(By.XPATH, COMMENT_X)
        comments = list(map(lambda x: x.text, comments))
        return comments

    def get_articles(self):
        articles = self.driver.find_elements(By.XPATH, ARTICLE_X)
        return list(map(lambda x: x.text, articles))

    def get_not_answered_number(self):
        return int(self.driver.find_element(By.XPATH, NOT_ANSWERED_X).text)