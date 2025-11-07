#!/usr/bin/env python3
import json
import unicodedata
from pathlib import Path

def clean_text(s):
    if not s:
        return ''
    s=unicodedata.normalize('NFKC',s)
    return s.strip()

def main():
    files=list(Path('.').glob('books_*.json'))
    if not files:
        return
    clean=[]
    for f in files:
        try:
            data=json.loads(f.read_text())
        except Exception:
            continue
        for b in data:
            b['title']=clean_text(b.get('title',''))
            b['description']=clean_text(b.get('description',''))
            if isinstance(b.get('price'),str):
                try:
                    b['price']=float(b['price'].replace('£','').replace('Â',''))
                except Exception:
                    b['price']=0.0
            clean.append(b)
    Path('books_clean.json').write_text(json.dumps(clean,ensure_ascii=False,indent=2))

if __name__=='__main__':
    main()
