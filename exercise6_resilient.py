#!/usr/bin/env python3
import requests
import logging
import time 
import random
from requests.adapters import HTTPAdapter
from requests.packages.urllib3.util.retry import Retry
from bs4 import BeautifulSoup

def create_session():
    s=requests.Session()
    retry=Retry(total=5,backoff_factor=1,status_forcelist=[429,500,502,503,504])
    s.mount('http://',HTTPAdapter(max_retries=retry))
    s.mount('https://',HTTPAdapter(max_retries=retry))
    return s

def respectful_delay(min_delay=1,max_delay=3):
    time.sleep(random.uniform(min_delay,max_delay))

def main():
    logging.basicConfig(level=logging.INFO,filename='resilient.log',filemode='a',format='%(asctime)s %(levelname)s %(message)s')
    session=create_session()
    url='https://books.toscrape.com/catalogue/page-1.html'
    try:
        respectful_delay()
        r=session.get(url,timeout=10)
        r.raise_for_status()
        BeautifulSoup(r.content,'html.parser')
        logging.info('success %s',url)
    except Exception as e:
        logging.exception('failed %s',url)

if __name__=='__main__':
    main()
