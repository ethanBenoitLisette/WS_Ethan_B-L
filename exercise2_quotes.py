import requests
import json
from bs4 import BeautifulSoup
from datetime import datetime
from pathlib import Path
import shelve

BASE_URL = "http://quotes.toscrape.com"


def fetch(url, session):
    """Télécharge une page web et gère les erreurs HTTP."""
    r = session.get(url, timeout=10)
    r.raise_for_status()
    return r


def get_author_data(url, session, cache):
    """Récupère (et met en cache) les informations d’un auteur."""
    if url in cache:
        return cache[url]

    try:
        r = fetch(url, session)
        s = BeautifulSoup(r.content, "html.parser")

        bio = s.select_one(".author-description")
        bio = bio.get_text(strip=True) if bio else ""

        born = s.select_one(".author-born-date")
        born = born.get_text(strip=True) if born else ""

        born_loc = s.select_one(".author-born-location")
        born_loc = born_loc.get_text(strip=True) if born_loc else ""

        died = ""  # Ce site n’a pas de date de décès

        data = {
            "bio": bio,
            "born": born,
            "born_location": born_loc,
            "died": died,
            "url": url,
        }

        cache[url] = data
        return data

    except Exception as e:
        print(f"⚠️ Erreur lors du chargement de la page auteur : {url} — {e}")
        return {"url": url, "error": str(e)}


def main():
    """Scraper principal pour quotes.toscrape.com"""
    session = requests.Session()
    base = BASE_URL + "/page/{}/"
    quotes = []

    cachefile = "quotes_authors_cache"
    print("💬 Démarrage du scraping du site Quotes to Scrape...")

    with shelve.open(cachefile) as cache:
        page = 1
        while True:
            try:
                r = fetch(base.format(page), session)
            except requests.exceptions.HTTPError as e:
                if r.status_code == 404:
                    print("✅ Fin du site atteinte (404).")
                    break
                else:
                    print(f"⚠️ Erreur HTTP ({r.status_code}) sur la page {page}: {e}")
                    break
            except Exception as e:
                print(f"❌ Erreur sur la page {page}: {e}")
                break

            s = BeautifulSoup(r.content, "html.parser")
            items = s.select("div.quote")
            if not items:
                break

            for it in items:
                try:
                    text = it.select_one("span.text").get_text(strip=True)
                    author = it.select_one("small.author").get_text(strip=True)
                    author_url = BASE_URL + it.select_one("a")["href"]
                    tags = [t.get_text(strip=True) for t in it.select("div.tags a.tag")]

                    author_data = get_author_data(author_url, session, cache)

                    quotes.append({
                        "text": text,
                        "author": author,
                        "author_url": author_url,
                        "tags": tags,
                        "author_data": author_data,
                    })
                except Exception as e:
                    print(f"⚠️ Erreur sur une citation : {e}")
                    continue

            print(f"📄 Page {page} : {len(items)} citations récupérées.")
            page += 1

    # Sauvegarde du JSON
    ts = datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
    out = Path(f"quotes_{ts}.json")
    out.write_text(json.dumps(quotes, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"💾 Fichier enregistré : {out}")
    # print(f"🧠 Auteurs mis en cache : {len(cache)}")
    print(cache)


if __name__ == "__main__":
    main()
