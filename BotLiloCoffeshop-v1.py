"""
Created on Fri Aug 29 10:51:03 2025
@author: Minotauro

pip install selenium
pip install selenium-wire
pip install beautifulsoup4
pip install pynput
pip install pandas
pip install openpyxl
pip install blinker==1.4
"""

import time
import pandas as pd
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By
from selenium.common.exceptions import TimeoutException
from pynput.keyboard import Key, Controller

def start_browser(headless: bool = False):
    options = webdriver.ChromeOptions()
    options.add_argument("--start-maximized")
    options.add_argument("--disable-blink-features=AutomationControlled")

    if headless:
        options.add_argument("--headless=new")

    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)
    return driver

def remove_modal_if_exists(driver, xpath, timeout):
    try:
        modal = WebDriverWait(driver, timeout).until(
            EC.presence_of_element_located((By.XPATH, xpath))
        )

        close_btn = WebDriverWait(driver, timeout).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "button[aria-label='Close dialog']"))
        )
        close_btn.click()
    except TimeoutException:
        print("⏩ No apareció el modal en los primeros", timeout, "segundos.")

def scrape_products(driver):
    data = []
    products = WebDriverWait(driver, 20).until(
        EC.presence_of_all_elements_located((By.CSS_SELECTOR, "a.product article.card"))
    )
    
    for product in products:
        try:
            title_el = product.find_element(By.CSS_SELECTOR, "h4.card-title a")
            title = title_el.text.strip()
            link = title_el.get_attribute("href")

            price_el = product.find_element(By.CSS_SELECTOR, ".card-text--price .price")
            price = price_el.text.strip()

            img_el = product.find_element(By.CSS_SELECTOR, "img.card-image")
            img = img_el.get_attribute("src")

            brand = product.find_element(By.CSS_SELECTOR, ".card-text--brand").text.strip()

            summary = ""
            try:
                summary = product.find_element(By.CSS_SELECTOR, ".card-text--summary").text.strip()
            except:
                pass 

            sku = product.get_attribute("data-entity-id")

            data.append({
                "Title": title,
                "URL": link,
                "Price": price,
                "Image": img,
                "Brand": brand,
                "Summary": summary,
                "SKU/ID": sku
            })

        except Exception as e:
            print("Error", e)

    return data

def main():
    page_size = 100
    all_data = []
    output_file = "coffee.xlsx"
    driver = start_browser()
    base_url = "https://prima-coffee.com/brew/coffee?products.size=100&products.sort.0.field=price&products.sort.0.order=asc"

    try:
        driver.get("https://prima-coffee.com/brew/coffee")
        pagination_info = driver.find_element(By.CSS_SELECTOR, "div.pagination-info")
        text = pagination_info.text
        total_items = int(text.split("of")[1].split()[0])
        print(total_items)
        
        pages = (total_items // page_size) + (1 if total_items % page_size != 0 else 0)
        
        for i in range(pages):
            offset = i * page_size
            url = f"{base_url}&products.from={offset}"
            driver.get(url)
            remove_modal_if_exists(driver, "/html/body/div[16]/div/div[2]", 10)
            time.sleep(5)

            page_data = scrape_products(driver)
            all_data.extend(page_data)

        df = pd.DataFrame(all_data)
        df.to_excel(output_file, index=False)
        
    except Exception as e:
        print("Error:", e)
    driver.quit()
    
if __name__ == "__main__":
    main()