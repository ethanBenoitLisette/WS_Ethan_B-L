#!/usr/bin/env python3
import requests
import json
from bs4 import BeautifulSoup
from pathlib import Path

def fetch(url,session):
    r=session.get(url,timeout=10)
    r.raise_for_status()
    return r

def main():
    session=requests.Session()
    r=fetch('https://books.toscrape.com/',session)
    s=BeautifulSoup(r.content,'html.parser')
    cats=s.select('div.side_categories ul li ul li a')
    tree={}
    for c in cats:
        name=c.get_text(strip=True)
        href=c['href']
        tree[name]={
            'url':'https://books.toscrape.com/'+href,
            'count':0,
            'avg_price':0.0,
            'min_price':None,
            'max_price':None
        }
    for name,info in tree.items():
        try:
            r=fetch(info['url'],session)
            s=BeautifulSoup(r.content,'html.parser')
            prices=[]
            for p in s.select('article.product_pod'):
                price_text=p.select_one('p.price_color').get_text(strip=True)
                prices.append(float(price_text.replace('£','').replace('Â','')))
            info['count']=len(prices)
            if prices:
                info['avg_price']=sum(prices)/len(prices)
                info['min_price']=min(prices)
                info['max_price']=max(prices)
        except Exception:
            continue
    Path('categories.json').write_text(json.dumps(tree,ensure_ascii=False,indent=2))

if __name__=='__main__':
    main()
