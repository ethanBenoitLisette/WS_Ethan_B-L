#!/usr/bin/env python3
import requests
import csv
from bs4 import BeautifulSoup
from datetime import datetime
from pathlib import Path


def fetch(url: str, session: requests.Session) -> requests.Response:
    """Télécharge une page web avec gestion d’erreurs."""
    r = session.get(url, timeout=10)
    r.raise_for_status()
    return r


def parse_job(el: BeautifulSoup) -> dict:
    """Extrait les informations principales d’une carte d’offre d’emploi."""
    title = el.find("h2").get_text(strip=True)
    company = el.find("h3").get_text(strip=True)
    location = el.find("p", class_="location").get_text(strip=True) if el.find("p", class_="location") else ""
    link = el.find("a", href=True)["href"]
    date = el.find("time")["datetime"] if el.find("time") else ""

    return {
        "title": title,
        "company": company,
        "location": location,
        "url": link,
        "date": date,
    }


def main():
    """Scraper principal : récupère toutes les offres contenant 'Python'."""
    session = requests.Session()
    base_url = "https://realpython.github.io/fake-jobs/"

    print("💼 Démarrage du scraping des offres d'emploi...")

    try:
        r = fetch(base_url, session)
    except Exception as e:
        print(f"❌ Erreur lors du téléchargement de la page : {e}")
        return

    s = BeautifulSoup(r.content, "html.parser")
    jobs = []

    for card in s.select("div.card"):
        try:
            job = parse_job(card)
            if "python" in job["title"].lower() or "python" in job["company"].lower():
                jobs.append(job)
        except Exception as e:
            print(f"⚠️ Erreur sur une carte d'offre : {e}")
            continue

    if not jobs:
        print("⚠️ Aucune offre contenant 'Python' n’a été trouvée.")
        return

    # Génération du nom du fichier de sortie
    ts = datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
    out = Path(f"fake_jobs_python_{ts}.csv")

    # Écriture dans le CSV
    with out.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["title", "company", "location", "url", "date"])
        writer.writeheader()
        writer.writerows(jobs)

    print(f"✅ {len(jobs)} offres enregistrées dans {out}")


if __name__ == "__main__":
    main()
