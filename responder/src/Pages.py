from xml.etree.ElementTree import Comment
from selenium import webdriver
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.by import By
from selenium.webdriver import DesiredCapabilities
from selenium.webdriver.support import expected_conditions as EC
from src.Comments import Comment
import pickle
import time
import datetime

import src.WbConstants as wb, src.OzConstants as oz

class Page:
    
    def __init__(self, url, driver_path, browser, port="9222", longsleep=5, shortsleep=0.5, wait=20):
        self.url = url
        self.port = port
        self.longsleep = longsleep
        self.shortsleep = shortsleep
        self.tile = None
        if browser == 'firefox':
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
        
        elif browser == 'chrome':
            options = webdriver.ChromeOptions()
            options.add_experimental_option("debuggerAddress", "127.0.0.1:"+self.port)
            self.driver = webdriver.Chrome(executable_path=driver_path, chrome_options=options)
        self.wait = WebDriverWait(self.driver, wait)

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

    def implicitly_wait(self, seconds):
        self.driver.implicitly_wait(seconds)

    def refresh(self):
        self.driver.refresh()
        time.sleep(self.longsleep)

    def wait_load(self):
        assert(self.title != None)
        self.wait.until(EC.title_is(self.title))
        # time.sleep(self.longsleep)

class WbPage(Page):

    def __init__(self, url, driver_path, browser, port="9222", longsleep=5, shortsleep=0.5, wait=20):
        super().__init__(url, driver_path, browser, port, longsleep, shortsleep, wait)
        self.title = wb.TITLE_TEXT

    # def wait_load(self):
    #     print(self.driver.title)
    #     self.wait.until(EC.title_is(wb.TITLE_TEXT))
    #     time.sleep(self.longsleep())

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

    def get_dates(self):
        dates = self.driver.find_elements(By.XPATH, wb.DATE_X)
        return [
            int(datetime.datetime.strptime(
                d.text, "%d.%m.%Y").timestamp())         
            for d in dates
            ]

    def get_names(self):
        names = self.driver.find_elements(By.XPATH, wb.NAME_X)
        return [n.text for n in names]

    def get_not_answered_number(self):
        return int(self.driver.find_element(By.XPATH, wb.NOT_ANSWERED_X).text)

    
    def answer(self, answer, button, field, submit):
        self.wait.until(EC.element_to_be_clickable(button)).click()
        self.wait.until(EC.element_to_be_clickable(field)).clear()
        self.wait.until(EC.element_to_be_clickable(field)).send_keys(answer)
        time.sleep(self.shortsleep)
        self.wait.until(EC.element_to_be_clickable(submit)).click()

    
    def comments(self):
        # time.sleep(self.longsleep) 
        # count = 0
        not_answered_num = self.get_not_answered_number()
        while not_answered_num != 0:
            stars = self.get_stars()
            fields = self.get_input_fields()
            open_buttons = self.get_open_buttons()
            submit_buttons = self.get_submit_buttons()
            articles = self.get_articles()
            comments = self.get_comments()
            dates = self.get_dates()
            names = self.get_names()
            print(dates)
            print(names)
            for article,  star,  comment,  date,  name,  button,       field,  submit in zip(
                articles, stars, comments, dates, names, open_buttons, fields, submit_buttons):
                yield Comment(article, star, comment, date, name,"wildberries", self.answer, button, field, submit)
                # if count >= self.maxanswers:
                #     return
            self.refresh()
            # self.wait_load()
            not_answered_num = self.get_not_answered_number()

class OzPage(Page):

    def __init__(self, url, driver_path, browser, port="9222", longsleep=5, shortsleep=0.5, wait=20):
        super().__init__(url, driver_path, browser, port, longsleep, shortsleep, wait)
        self.title = oz.TITLE_TEXT

    # def wait_load(self):
    #     self.wait.until(EC.title_is(oz.TITLE_TEXT))
    #     time.sleep(self.longsleep())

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
        articles = self.driver.find_elements(By.CLASS_NAME, oz.ARTICLE_CLASS_NAME)
        return list(map(lambda x: x.text, articles))

    def get_names(self):
        names = self.driver.find_elements(By.XPATH, oz.NAME_X)
        return list(map(lambda x: x.text, names))

    def get_dates(self):
        dates = self.driver.find_elements(By.XPATH, oz.DATE_X)
        return [
            int(datetime.datetime.strptime(
                d.text, "%d.%m.%Y\n%H:%M").timestamp())         
            for d in dates
            ]

    def get_open_buttons(self):
        buttons = self.driver.find_elements(By.XPATH, oz.OPEN_BUTTON_X)
        return buttons

    def get_input_field(self):
        return self.driver.find_element(By.TAG_NAME, oz.INPUT_TAG)

    def get_submit_button(self):
        return self.driver.find_element(By.XPATH, oz.SUBMIT_BUTTON_X)

    def close_input(self):
        close_button = self.driver.find_element(By.CLASS_NAME, oz.CLOSE_BUTTON_CLASS_NAME)
        self.wait.until(EC.element_to_be_clickable(close_button)).click()

    def answer(self, answer, button):
        self.wait.until(EC.element_to_be_clickable(button)).click()
        time.sleep(self.shortsleep)
        field = self.get_input_field()
        self.wait.until(EC.element_to_be_clickable(field)).clear()
        self.wait.until(EC.element_to_be_clickable(field)).send_keys(answer)
        time.sleep(self.shortsleep)
        submit = self.get_submit_button()
        self.wait.until(EC.element_to_be_clickable(submit)).click()
        time.sleep(self.shortsleep)
        self.close_input()

    
    def comments(self):
        # time.sleep(self.longsleep)
        # count = 0
        not_answered_num = self.get_not_answered_number()
        while not_answered_num != 0:
            time.sleep(self.longsleep)
            stars = self.get_stars()
            open_buttons = self.get_open_buttons()
            articles = self.get_articles()
            comments = self.get_comments()
            dates = self.get_dates()
            names = self.get_names()
            # print(dates)
            # print(articles)
            # print(names)
            for article,  star,  comment,  date,  name,  button in zip(
                articles, stars, comments, dates, names, open_buttons):
                yield Comment(article, star, comment, date, name,"ozon", self.answer, button)
                # count += 1
                # if count >= self.maxanswers:
                #     return
            self.refresh()
            # self.wait_load()
            not_answered_num = self.get_not_answered_number()