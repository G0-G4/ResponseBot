from selenium import webdriver
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.by import By
from fake_useragent import UserAgent
from selenium.webdriver import DesiredCapabilities
from selenium.webdriver.support import expected_conditions as EC
import pickle
import time

from .Constants import WbConstants as wb, OzConstants as oz

class Page:
    
    def __init__(self, url, driver_path, browser):
        self.url = url
        agent = UserAgent()
        # options.add_argument("debuggerAddress", "localhost:8080")
        # options.add_experimental_option("debuggerAddress", "localhost:8080")
        # options.set_preference("general.useragent.override", agent.random)
        if browser == 'Firefox':
            options = webdriver.FirefoxOptions()
            profile = webdriver.FirefoxProfile('settings\\profile')
            options.set_preference("dom.webdriver.enabled", False)
            options.set_preference("useAutomationExtension", False)
            options.set_preference("general.useragent.override","Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:102.0) Gecko/20100101 Firefox/102.0")

            profile.set_preference("dom.webdriver.enabled", False)
            profile.set_preference('useAutomationExtension', False)
            profile.set_preference("general.useragent.override","Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:102.0) Gecko/20100101 Firefox/102.0")
            profile.update_preferences()
            desired = DesiredCapabilities.FIREFOX
            self.driver = webdriver.Firefox(
                firefox_profile=profile,
                executable_path=driver_path,
                options=options,
                desired_capabilities = desired)
        
        elif browser == 'Chrome':
            options = webdriver.ChromeOptions()
            options.add_experimental_option("debuggerAddress", "127.0.0.1:9222")
            # options.add_argument("--disable-blink-features=AutomationControlled")
            self.driver = webdriver.Chrome(executable_path=driver_path, chrome_options=options)

        elif browser == 'Edge':
            options = webdriver.EdgeOptions()
            self.driver = webdriver.Edge(executable_path=driver_path)
        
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
        # time.sleep(3)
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

    def wait_load(self):
        raise NotImplementedError()

    def refresh(self):
        self.driver.refresh()


class WbPage(Page):

    def __init__(self, url, driver_path, driver):
        super().__init__(url, driver_path, driver)

    def wait_load(self):
        print(self.driver.title)
        self.wait.until(EC.title_is(wb.TITLE_TEXT))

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

    def wait_load(self):
        self.wait.until(EC.title_is(oz.TITLE_TEXT))

    def get_stars(self):
        cards = self.driver.find_elements(By.CLASS_NAME, oz.CARD_CLASS_NAME)
        stars = []
        for card in cards:
            s = card.find_elements(By.XPATH, oz.ACTIVE_STAR_X)
            stars.append(len(s))
        return stars

    def get_comments(self):
        textblocks = self.driver.find_elements(By.CLASS_NAME, oz.TEXTBLOCK_CLASS_NAME)
        print(len(textblocks))
        comments = []
        for t in textblocks:
            t = t.find_elements(By.XPATH, "./child::*")
            comments.append(' '.join(map(lambda x: x.text, t)))
        return comments

    def get_not_answered_number(self):
        n = self.driver.find_element(By.XPATH, oz.NOT_ANSWERED_X).text
        if '+' in n:
            return int(n[:-1])
        return int(n)

    def get_articles(self):
        cards = self.driver.find_elements(By.CLASS_NAME, oz.CARD_CLASS_NAME)
        articles = []
        for c in cards:
            articles.append(c.find_element(By.XPATH, oz.ARTICLE_X).text)
        return articles

    def get_open_buttons(self):
        buttons = self.driver.find_elements(By.XPATH, oz.OPEN_BUTTON_X)
        # print(buttons)
        return buttons

    def get_input_field(self):
        return self.driver.find_element(By.TAG_NAME, oz.INPUT_TAG)

    def get_submit_button(self):
        return self.driver.find_element(By.XPATH, oz.SUBMIT_BUTTON_X)

    def close_input(self):
        close_button = self.driver.find_element(By.CLASS_NAME, oz.CLOSE_BUTTON_CLASS_NAME)
        self.wait.until(EC.element_to_be_clickable(close_button)).click()