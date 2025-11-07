#!/usr/bin/env python3
import json
import statistics
from pathlib import Path
import matplotlib.pyplot as plt

def main():
    files=list(Path('.').glob('books_*.json'))
    if not files:
        return
    data=[]
    for f in files:
        data.extend(json.loads(f.read_text()))
    by_rating={}
    for b in data:
        r=b.get('rating',0)
        by_rating.setdefault(r,[]).append(b.get('price',0.0))
    ratings=sorted(by_rating.keys())
    avg=[statistics.mean(by_rating[r]) for r in ratings if by_rating[r]]
    plt.figure()
    plt.plot(ratings,avg,marker='o')
    plt.xlabel('rating')
    plt.ylabel('average_price')
    plt.title('Average price per rating')
    out='market_report.pdf'
    plt.savefig(out)

if __name__=='__main__':
    main()
