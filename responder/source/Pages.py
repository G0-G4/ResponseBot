import datetime
import pickle
import time
import logging
from xml.etree.ElementTree import Comment

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import StaleElementReferenceException, NoSuchElementException
from selenium.webdriver.chrome.service import Service

import source.OzConstants as oz
import source.WbConstants as wb
from source.Comments import Comment
from source.CommentsIterator import CommentsIterator

logger = logging.getLogger(__name__)


class Page(CommentsIterator):
    
    def __init__(self, driver_path, port="9222", longsleep=5, shortsleep=0.5, wait=20):
        self.port       = port
        self.longsleep  = longsleep
        self.shortsleep = shortsleep
        self.tile = None
        options = webdriver.ChromeOptions()
        options.add_experimental_option("debuggerAddress", "127.0.0.1:"+self.port)
        service = Service(executable_path=driver_path)
        self.driver = webdriver.Chrome(service=service, options=options)
        self.wait = WebDriverWait(self.driver, wait)

    def close(self):
        self.driver.close()

    def add_cookies(self, cookies_path):
        cookies = pickle.load(open(cookies_path, "rb"))
        for cookie in cookies:
            self.driver.add_cookie(cookie)
    
    def save_cookies(self, cookies_path):
        pickle.dump(self.driver.get_cookies() , open(cookies_path,"wb"))

    def implicitly_wait(self, seconds):
        self.driver.implicitly_wait(seconds)

    def refresh(self):
        self.driver.refresh()
        time.sleep(self.longsleep)

    def wait_load(self):
        assert(self.title != None)
        self.wait.until(EC.title_is(self.title))

    def comments(self) -> Comment:
        pass

class WbPage(Page):

    def __init__(self, driver_path, port="9222", longsleep=5, shortsleep=0.5, wait=20):
        super().__init__(driver_path, port, longsleep, shortsleep, wait)
        self.title = wb.TITLE_TEXT
        self.i = 1

    def check_page(self):
        res = self.driver.find_elements(By.XPATH, wb.TITLE_X)
        logger.debug(res)
        return bool(res)
    
    def get_stars(self):
        articles = self.driver.find_elements(By.CLASS_NAME,
            wb.CARD_CLASS_NAME)
        logger.debug(len(articles))
        stars = []
        for article in articles:
            rating = 0
            st = article.find_elements(By.XPATH, wb.STAR_X)
            for s in st:
                if s.get_attribute('style') == 'width: 16px;':
                    rating += 1
            stars.append(rating)
        logger.debug(stars)
        return stars

    def get_input_fields(self):
        input_fields = self.driver.find_elements(By.TAG_NAME, wb.TEXTAREA_TAG)
        logger.debug(len(input_fields))
        return input_fields

    def get_open_buttons(self):
        res = self.driver.find_elements(By.XPATH, wb.OPEN_BUTTON_X)
        logger.debug(len(res))
        return res
    
    def close_input(self):
        close_button = self.driver.find_element(By.XPATH, wb.CLOSE_BUTTON_X)
        logger.debug(close_button)
        self.wait.until(EC.element_to_be_clickable(close_button)).click()

    def get_submit_buttons(self):
        submit_buttons = self.driver.find_elements(By.XPATH,
            wb.SUBMIT_BUTTON_X)
        logger.debug(len(submit_buttons))
        return submit_buttons

    def get_next_button(self):
        next_button = self.driver.find_elements(By.CLASS_NAME, wb.NEXT_BUTTON_CLASS_NAME)
        logger.debug(next_button)
        return next_button[1] if len(next_button) == 2 else None

    def get_comments(self):
        comments = self.driver.find_elements(By.XPATH, wb.COMMENT_X)
        comments = list(map(lambda x: x.text, comments))
        logger.debug(comments)
        return comments

    def get_articles(self):
        articles = self.driver.find_elements(By.CLASS_NAME,
            wb.CARD_CLASS_NAME)
        logger.debug(len(articles))
        return [a.find_element(By.XPATH, wb.ARTICLE_X).text for a in articles]

    def get_dates(self):
        dates = self.driver.find_elements(By.XPATH, wb.DATE_X)
        logger.debug(len(dates))
        return [
            int(datetime.datetime.strptime(
                d.text, "%d.%m.%Y").timestamp())         
            for d in dates
            ]

    def get_names(self):
        names = self.driver.find_elements(By.XPATH, wb.NAME_X)
        logger.debug(len(names))
        return [n.text for n in names]

    def get_not_answered_number(self):
        n = self.driver.find_element(By.XPATH, wb.NOT_ANSWERED_X).text
        logger.debug(n)
        if '+' in n:
            return int(n[:-1])
        return int(n)
    
    def __answer(self, answer, demo, button, field, submit):
        self.i += 1
        try:
            self.close_input()
        except (StaleElementReferenceException, NoSuchElementException) as e:
            logger.debug(f'no need in closing {type(e)}')
        self.wait.until(EC.element_to_be_clickable(button)).click()
        self.wait.until(EC.element_to_be_clickable(field)).clear()
        self.wait.until(EC.element_to_be_clickable(field)).send_keys(answer)
        if not demo:
            self.wait.until(EC.element_to_be_clickable(submit)).click()
        time.sleep(self.shortsleep)
    
    def comments(self) -> Comment:
        not_answered_num = self.get_not_answered_number()
        while not_answered_num != 0:
            stars          = self.get_stars()
            fields         = self.get_input_fields()
            open_buttons   = self.get_open_buttons()
            submit_buttons = self.get_submit_buttons()
            articles       = self.get_articles()
            comments       = self.get_comments()
            dates          = self.get_dates()
            names          = self.get_names()
            for article,  star,  comment,  date,  name,  button,       field,  submit in zip(
                articles, stars, comments, dates, names, open_buttons, fields, submit_buttons):
                yield Comment(article, star, comment, None, date, name,"wildberries", self.__answer, button, field, submit)
            self.refresh()
            not_answered_num = self.get_not_answered_number()

class OzPage(Page):

    def __init__(self, driver_path, port="9222", longsleep=5, shortsleep=0.5, wait=20):
        super().__init__(driver_path, port, longsleep, shortsleep, wait)
        self.title = oz.TITLE_TEXT
        self.times = 10

    def refresh(self):
        self.driver.refresh()
        time.sleep(self.shortsleep)
        self.wait.until(EC.element_to_be_clickable(self.get_tab())).click()
        time.sleep(self.longsleep)

    def get_tab(self):
        tab = self.driver.find_elements(By.CLASS_NAME, oz.TABS_CLASS)[1].find_elements(By.TAG_NAME, 'button')[2] # просмотренные
        logger.debug(tab)
        return tab

    def get_rows(self):
        rows = self.driver.find_elements(By.CLASS_NAME, oz.ROW_CLASS)[1:] # все кроме шапки
        logger.debug(f'кол-во строк {len(rows)}')
        return rows

    def get_cells(self, row):
        return row.find_elements(By.CLASS_NAME, oz.CELL_CLASS)

    def get_star(self, cells) -> int:
        logger.debug(cells[6].text)
        return int(cells[6].text)

    def get_comment(self, cells):
        logger.debug(cells[5].text)
        return cells[5].text

    def get_name_and_article(self, cells):
        logger.debug(cells[3].text)
        return cells[3].text.split('\n')

    def get_date(self, cells) -> int:
        logger.debug(cells[1].text)
        return int(datetime.datetime.strptime(cells[1].text, "%d.%m.%Y\n%H:%M").timestamp())   

    def get_open_button(self, cells):
        logger.debug(cells[5])
        return cells[5]

    def get_input_field(self):
        res = self.driver.find_element(By.TAG_NAME, oz.INPUT_TAG)
        logger.debug(res)
        return res

    def get_submit_button(self):
        res = self.driver.find_elements(By.CLASS_NAME, oz.SUBMIT_BUTTON_CLASS)[-1]
        logger.debug(res)
        return res

    def close_input(self):
        close_button = self.driver.find_element(By.CLASS_NAME, oz.CLOSE_BUTTON_CLASS_NAME)
        logger.debug(close_button)
        self.wait.until(EC.element_to_be_clickable(close_button)).click()

    def load_more(self) -> bool:
        logger.info('подгрузка отзывов')
        btns = self.driver.find_elements(By.CLASS_NAME, oz.LOAD_CLASS_NAME)
        logger.debug(len(btns))
        if(len(btns) != 2):
            logger.info('нет необходимости в подгрузке отзывов')
            return False
        btn = btns[-1]
        if btn.text == 'Сбросить фильтры':
            logger.info('товары не найдены')
            return False
        try:
            for _ in range(self.times):
                time.sleep(self.shortsleep)
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(self.shortsleep)
                self.wait.until(EC.element_to_be_clickable(btn)).click()
        except StaleElementReferenceException:
            ...
        time.sleep(self.shortsleep)
        self.driver.execute_script("window.scrollTo(0, 0);")
        time.sleep(self.shortsleep)
        logger.info('подгрузка отзывов закончена')
        return True

    def __answer(self, answer, demo, button):
        try:
            self.close_input()
        except (StaleElementReferenceException, NoSuchElementException) as e:
            logger.debug(f'no need in closing {type(e)}')
        self.wait.until(EC.element_to_be_clickable(button)).click()
        time.sleep(self.shortsleep)
        field = self.get_input_field()
        self.wait.until(EC.element_to_be_clickable(field)).clear()
        self.wait.until(EC.element_to_be_clickable(field)).send_keys(answer)
        time.sleep(self.shortsleep)
        submit = self.get_submit_button()
        if not demo:
            self.wait.until(EC.element_to_be_clickable(submit)).click()
        time.sleep(self.shortsleep)
        self.close_input()

    def comments(self) -> Comment:
        need_load_more = True
        while need_load_more:
            need_load_more = self.load_more()
            for row in self.get_rows():
                cells = self.get_cells(row)
                name, article = self.get_name_and_article(cells)
                star = self.get_star(cells)
                comment = self.get_comment(cells)
                date = self.get_date(cells)
                button = self.get_open_button(cells)
                yield Comment(article, star, comment, None, date, name,"ozon", self.__answer, button)
            self.refresh()
