import requests
import json
from bs4 import BeautifulSoup
from datetime import datetime
from pathlib import Path
import re

BASE_URL = "https://books.toscrape.com/"


def to_float(price: str) -> float:
    """Convertit une chaîne de prix en float."""
    return float(price.replace("£", "").replace("Â", "").strip())


def rating_to_int(tag: str) -> int:
    """Convertit la note textuelle en valeur numérique."""
    mapping = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}
    for k, v in mapping.items():
        if k.lower() in tag.lower():
            return v
    return 0


def fetch(url: str, session: requests.Session) -> requests.Response:
    """Télécharge une page avec gestion des erreurs."""
    r = session.get(url, timeout=10)
    r.raise_for_status()
    return r


def parse_book(url: str, session: requests.Session) -> dict:
    """Extrait toutes les informations détaillées d’un livre."""
    r = fetch(url, session)
    s = BeautifulSoup(r.content, "html.parser")

    title = s.select_one("div.product_main h1").get_text(strip=True)
    price = to_float(s.select_one("p.price_color").get_text())
    rating = rating_to_int(" ".join(s.select_one("p.star-rating")["class"]))

    # Description
    desc_el = s.select_one("#product_description")
    description = ""
    if desc_el:
        p = desc_el.find_next_sibling("p")
        description = p.get_text(strip=True) if p else ""

    # Stock disponible
    instock = s.select_one("p.instock.availability").get_text(strip=True)
    m = re.search(r"(\d+)", instock)
    stock = int(m.group(1)) if m else 0

    # Catégories
    category = [a.get_text(strip=True) for a in s.select("ul.breadcrumb li a")]

    # Image haute définition
    img_el = s.select_one("div.item.active img")
    if not img_el:
        img_el = s.select_one("div.thumbnail img")  # fallback
    image = img_el["src"] if img_el else ""
    image_url = BASE_URL + image.replace("../", "")

    return {
        "title": title,
        "price": price,
        "rating": rating,
        "category": category,
        "description": description,
        "stock": stock,
        "image_url": image_url,
        "url": url,
    }


def main():
    """Scraper principal pour books.toscrape.com"""
    session = requests.Session()
    base = BASE_URL + "catalogue/page-{}.html"
    page = 1
    books = []

    print("📘 Démarrage du scraping du site Books to Scrape...")

    while True:
        try:
            r = fetch(base.format(page), session)
        except Exception:
            break

        s = BeautifulSoup(r.content, "html.parser")
        items = s.select("article.product_pod h3 a")
        if not items:
            break

        for a in items:
            href = a["href"]
            # Normalisation de l’URL
            if not href.startswith("catalogue/"):
                href = "catalogue/" + href
            url = BASE_URL + href.replace("../", "")
            try:
                book = parse_book(url, session)
                books.append(book)
                print(f"✔️ {book['title']}")
            except Exception as e:
                print(f"⚠️ Erreur sur {url}: {e}")
                continue

        page += 1

    ts = datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
    out = Path(f"books_{ts}.json")
    out.write_text(json.dumps(books, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"💾 Scraping terminé — {len(books)} livres enregistrés dans {out}")


if __name__ == "__main__":
    main()
