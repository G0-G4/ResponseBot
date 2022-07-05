from selenium import webdriver
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.by import By
import time
import pickle

class Bot:

    def __init__(self, url):
        self.url = url
        # self.driver = webdriver.Chrome(executable_path="D:\\gog\\projects\\wbresponder\\chromeDriver\\chromedriver.exe")
        self.driver = webdriver.Firefox(executable_path="D:\\gog\projects\\wbresponder\\firefoxDriver\\geckodriver.exe")

    def add_cookies(self):
        cookies = pickle.load(open("cookies.pkl", "rb"))
        for cookie in cookies:
            self.driver.add_cookie(cookie)
    
    def authorize(self):
        self.driver.get(self.url)
        self.add_cookies()

    def respond(self):
        
        articles = self.driver.find_elements(By.CLASS_NAME, 'cardArticlesContainer__twEzpZb8wR')
        for article in articles:
            stars = article.find_elements(By.XPATH, ".//div[@class = 'starActive__3Io2s_fNwy one__2zmjnX6XEW']")
            num = article.find_element(By.XPATH, ".//span[@class = 'text__1R_iDETVqK size-h3__3_uW4kdzSO color-Black__VhYskwjFAZ']")
            print(f"{num.text=} stars = {len(stars)}")


    def generate_answer(self):
        ...