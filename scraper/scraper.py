from bs4 import BeautifulSoup
import requests
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
import time
import sys
import re
import datetime
import pandas as pd
import csv
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from database import insert
from database import read
import argparse
exports_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'exports'))



parser = argparse.ArgumentParser(description="Scrape leads from Clutch.co")
parser.add_argument('--filter', type=str, required=True, help='Industry filter (e.g. ecommerce)')
parser.add_argument('--export', type=str, choices=['csv', 'excel'], required=False, help='Export format: csv or excel',default = None)
parser.add_argument('--date', type=str, required=False, help='Scrape date to export (format: YYYY-MM-DD)',default=None)

args = parser.parse_args()
industry_filter = args.filter.lower()
export_format = args.export.lower() if args.export else None
export_date = args.date

if(not export_format):
    count = 0 
    nextpage =  True

    # this is for not opening the chrome visibily
    chrome_options = Options()
    # chrome_options.add_argument("--headless=new")  # use the *new* headless mode
    # chrome_options.add_argument("--disable-gpu")
    # chrome_options.add_argument("--window-size=1920,1080")
    # chrome_options.add_argument("--no-sandbox")
    # chrome_options.add_argument("--disable-dev-shm-usage")

    #this is a fake agent
    chrome_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36")

    while(nextpage):
        try:
            driver =  webdriver.Chrome(options= chrome_options)
            #this for loading the page on driver and get source code
            driver.get(f'https://clutch.co/developers?page={count}')
            time.sleep(3)
            soup = BeautifulSoup(driver.page_source, 'lxml')
            industry = re.compile(re.escape(industry_filter), re.IGNORECASE)
            
            name = "NULL"
            job_title = "NULL"
            scrape_date = str(datetime.date.today())

            #this is the logic for next page
            if(soup.find_all('a',class_="sg-pagination-v2-page-actions sg-pagination-v2-next sg-pagination-v2-disabled")):
                nextpage = False

            section = soup.find('section', class_="directory-only-related-block sg-container")
            if not section:
                print("No directory section found.")
                break

            matches = section.find_all('li', class_='provider-list-item')
            if not matches:
                print("No matches found...")
                break

            for match in matches:
                indus_matches = match.find_all('div',class_="provider__services-list-item")
                matched = False
                for indus_match in indus_matches:
                    print(indus_match.text.strip('-'))
                    if industry.search(indus_match.get_text(strip=True).replace('-','')):
                        matched = True
                        break

                if not matched:
                    continue

                company = match.find('h3',class_="provider__title")
                if not company:
                    print("did not find the company...")
                source_url = company.a['href']
                company = company.text.strip()
                print(company)
                driver1 = webdriver.Chrome(options= chrome_options)
                driver1.get(source_url)
                soup1 = BeautifulSoup(driver1.page_source, 'lxml')
                time.sleep(3)
                try:
                    company_website = soup1.find('a',class_="sg-button-v2 website-link__item sg-button-v2--primary")['href']
                except:
                    company_website = "NULL"
                if not company_website:
                    company_website = "NULL"
                driver1.quit()


                phone = match.find('meta',itemprop = "telephone")
                if(phone):
                    phone = phone['content']
                website = re.search(r'(?:u=(https|http)[%0-9A-Z]+)([\s.\w-]+\.\w+)',company_website)
                if website:
                    company_website = website.group(1) + "://" + website.group(2)
                else:
                    company_website = "NULL"
                print(company_website)
                try:
                    driver2 = webdriver.Chrome(options= chrome_options)
                    driver2.get(company_website)
                    soup2 = BeautifulSoup(driver2.page_source,'lxml')
                    time.sleep(3)
                    email = soup2.find('a', href=re.compile(r'^mailto:')).text
                    if not email:
                        email = "NULL"    
                except:
                    email = "NULL"

                finally:
                    try:
                        insert.insert_sql(name,job_title,email,company,phone,company_website,source_url,industry_filter)
                        driver2.quit()
                    except:
                        print("cannot inserted..")
                        pass
            count += 1
            print(count)
            driver.quit()
        except Exception as e:
            print(f"Unhandled error on page {count}: {e}")
            driver.quit()
            break    
        finally:
            try:
                driver.quit()
            except:
                pass
        
if (export_format):
    data = read.read_Sql(industry_filter,scrape_date=export_date)
    df = pd.DataFrame(data)
    filename_suffix = f"{industry_filter}_{export_date}" if export_date else industry_filter

    if export_format == "csv":
        csv_path = os.path.join(exports_dir, f"leads_{filename_suffix}.csv")
        df.to_csv(csv_path,index=False)

    if export_format == "excel":
        excel_path = os.path.join(exports_dir, f"leads_{filename_suffix}.xlsx")
        df.to_excel(excel_path,index=False)




