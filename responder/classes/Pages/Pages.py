from selenium import webdriver
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.by import By
from fake_useragent import UserAgent
import pickle

from .Constants import WbConstants as wb, OzConstants as oz

class Page:
    
    def __init__(self, url, driver_path, driver):
        self.url = url
        agent = UserAgent()
        options = webdriver.FirefoxOptions()
        # profile = webdriver.FirefoxProfile('settings\\profile')
        options.set_preference("dom.webdriver.enabled", False)
        # options.set_preference("general.useragent.override", agent.random)

        if driver == 'Firefox':
            self.driver = webdriver.Firefox(
                # firefox_profile=profile,
                executable_path=driver_path,
                options=options)
        elif driver == 'Chrome':
            self.driver = webdriver.Chrome(executable_path=driver_path)
        self.wait = WebDriverWait(self.driver, 20)

    def close(self):
        self.driver.close()

    def add_cookies(self, cookies_path):
        cookies = pickle.load(open(cookies_path, "rb"))
        # print(type(cookies))
        # print(cookies, '\n--------\n')
        for cookie in cookies:
            # print(cookie)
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
        raise NotImplementedError()

    def get_stars(self):
        raise NotImplementedError()

    def get_input_fields(self):
        raise NotImplementedError()

    def get_next_button(self):
        raise NotImplementedError()

    def implicitly_wait(self, seconds):
        self.driver.implicitly_wait(seconds)

    def get_comments(self):
        raise NotImplementedError()
    
    def get_articles(self):
        raise NotImplementedError()

    def get_not_answered_number(self):
        raise NotImplementedError()

    def refresh(self):
        self.driver.refresh()


class WbPage(Page):

    def __init__(self, url, driver_path, driver):
        super().__init__(url, driver_path, driver)

    def check_page(self):
        return bool(self.driver.find_elements(By.XPATH, wb.TITLE_X))
    
    def get_stars(self):
        articles = self.driver.find_elements(By.CLASS_NAME,
            wb.ARTICLE_CONTAINER_CLASS_NAME)
        stars = []
        for article in articles:
            s = article.find_elements(By.XPATH, wb.ACTIVE_STAR_X)
            stars.append(len(s))
        return stars

    def get_input_fields(self):
        input_fields = self.driver.find_elements(By.TAG_NAME, wb.TEXTAREA_TAG)
        return input_fields

    def get_open_buttons(self):
        open_buttons = self.driver.find_elements(By.CLASS_NAME,
            wb.OPEN_BUTTON_CLASS_NAME)
        return open_buttons

    def get_submit_buttons(self):
        submit_buttons = self.driver.find_elements(By.XPATH,
            wb.SUBMIT_BUTTON_X)
        return submit_buttons

    def get_next_button(self):
        next_button = self.driver.find_elements(By.XPATH, wb.NEXT_BUTTON_X)
        return next_button[0] if next_button else None

    def get_comments(self):
        comments = self.driver.find_elements(By.XPATH, wb.COMMENT_X)
        comments = list(map(lambda x: x.text, comments))
        return comments

    def get_articles(self):
        articles = self.driver.find_elements(By.XPATH, wb.ARTICLE_X)
        return list(map(lambda x: x.text, articles))

    def get_not_answered_number(self):
        return int(self.driver.find_element(By.XPATH, wb.NOT_ANSWERED_X).text)


class OzPage(Page):

    def get_stars():
        ...
