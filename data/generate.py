"""Régénère fake_offers.json (dates relatives au jour de génération)."""
import json
from datetime import date, timedelta
from pathlib import Path

CITIES = [("Nancy", "54000", 48.692, 6.184), ("Toul", "54200", 48.675, 5.892),
          ("Metz", "57000", 49.119, 6.176), ("Épinal", "88000", 48.173, 6.449),
          ("Strasbourg", "67000", 48.573, 7.752), ("Lyon", "69001", 45.764, 4.836)]
JOBS = ["Assistant marketing digital", "Développeur front-end", "Chargé de data logistique",
        "Assistant communication", "Designer UI", "Analyste data marketing",
        "Assistant commercial"]
FIRMS = ["Acme", "Société Exemple", "Entreprise Test", "Lorraine Démo", "Factice SA"]
today = date.today()
offers = []
for i in range(48):
    city, code, lat, lon = CITIES[i % 6]
    work = i % 3 != 0
    pay = (1100 + i % 5 * 100) if work else 660
    offers.append({
        "id": f"F{i:03}", "urlOrigine": f"https://example.org/offres/F{i:03}",
        "intitule": JOBS[i % 7], "entreprise": {"nom": FIRMS[i % 5]},
        "description": f"Offre factice : {JOBS[i % 7].lower()} à {city}.",
        "lieuTravail": {"commune": city, "codePostal": code, "latitude": lat, "longitude": lon},
        "typeContrat": "alternance" if work else "stage",
        "dureeMois": [12, 24][i % 2] if work else [2, 6][i % 2],
        "salaire": None if i % 11 == 0 else {"min": pay, "max": pay + 100},
        "dateCreation": str(today - timedelta(i % 30)),
        "dateLimite": str(today + timedelta(-2 if i % 17 == 5 else 90)),
    })
offers += [{**offers[n], "id": f"D{n}", "salaire": None} for n in (1, 2, 3)]
offers[7]["entreprise"] = offers[8]["intitule"] = None
offers.append({**offers[0], "id": "R1", "urlOrigine": None})
path = Path(__file__).with_name("fake_offers.json")
path.write_text(json.dumps({"resultats": offers}, ensure_ascii=False, indent=1), "utf-8")
