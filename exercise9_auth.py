#!/usr/bin/env python3
import requests
from bs4 import BeautifulSoup

def main():
    s=requests.Session()
    login_url='http://quotes.toscrape.com/login'
    r=s.get(login_url,timeout=10)
    r.raise_for_status()
    soup=BeautifulSoup(r.content,'html.parser')
    token=soup.select_one('input[name="csrf_token"]')['value']
    payload={'csrf_token':token,'username':'test','password':'test'}
    r=s.post(login_url,data=payload,timeout=10)
    r.raise_for_status()
    r2=s.get('http://quotes.toscrape.com/',timeout=10)
    r2.raise_for_status()
    with open('protected_home.html','wb') as f:
        f.write(r2.content)

if __name__=='__main__':
    main()
