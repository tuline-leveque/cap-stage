"""Régénère fake_offers.json et seed.sql (dates relatives au jour de génération)."""
import json
import sys
import tempfile
from datetime import date, timedelta
from pathlib import Path

from sqlalchemy.orm import Session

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

# seed.sql reprend le résultat de l'import de ces mêmes offres
sys.path.insert(0, str(Path(__file__).parents[1] / "backend"))
from app.database import make_engine, run_sql  # noqa: E402
from app.dependencies import ingestion_service  # noqa: E402


def literal(column: str, value: object) -> str:
    if value is None:
        return "NULL"
    if column == "is_complete":
        return "TRUE" if value else "FALSE"
    return "'" + value.replace("'", "''") + "'" if isinstance(value, str) else str(value)


with tempfile.TemporaryDirectory() as tmp:
    engine = make_engine(f"sqlite:///{tmp}/seed.db")
    run_sql(engine, "schema.sql")
    with Session(engine) as db:
        ingestion_service(db).run()
    user = "0" * 31 + "1"
    with engine.begin() as conn:
        stamp = f"{today} 00:00:00"
        conn.exec_driver_sql('INSERT INTO "user" (id, email, name, created_at) VALUES (?,?,?,?)',
                             (user, "lea@example.org", "Léa", stamp))
        for n, (source_id, status) in enumerate([("F001", "applied"), ("F004", "saved")], 2):
            conn.exec_driver_sql(
                "INSERT INTO offer_tracking (id, user_id, offer_id, status, updated_at) "
                "SELECT ?, ?, id, ?, ? FROM offer WHERE source_id = ?",
                (f"{n:032}", user, status, stamp, source_id))
    lines = ["-- Fausses données (généré par generate.py)"]
    with engine.connect() as conn:
        for table, order in (('"user"', "id"), ("offer", "duplicate_of_id IS NOT NULL"),
                             ("offer_tracking", "id")):
            for row in conn.exec_driver_sql(f"SELECT * FROM {table} ORDER BY {order}").mappings():
                values = ", ".join(literal(k, v) for k, v in row.items())
                lines.append(f"INSERT INTO {table} ({', '.join(row)}) VALUES ({values});")
    engine.dispose()
Path(__file__).with_name("seed.sql").write_text("\n".join(lines) + "\n", "utf-8")
