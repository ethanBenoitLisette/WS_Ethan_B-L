#!/usr/bin/env python3
import subprocess
import sys
import os
import json
from datetime import datetime

def run_script(name):
    proc=subprocess.run([sys.executable,name],capture_output=True,text=True)
    return proc.returncode

def collect(prefix):
    files=[f for f in os.listdir('.') if f.startswith(prefix) and f.endswith('.json')]
    data=[]
    for f in files:
        try:
            with open(f,encoding='utf-8') as fp:
                data.extend(json.load(fp))
        except Exception:
            continue
    return data

def main():
    run_script('exercise1_books.py')
    run_script('exercise2_quotes.py')
    run_script('exercise3_fakejobs.py')
    books=collect('books_')
    quotes=collect('quotes_')
    out={
        'books_count':len(books),
        'quotes_count':len(quotes),
        'ts':datetime.utcnow().isoformat()
    }
    with open('multisource_summary.json','w',encoding='utf-8') as f:
        json.dump(out,f,ensure_ascii=False,indent=2)

if __name__=='__main__':
    main()
