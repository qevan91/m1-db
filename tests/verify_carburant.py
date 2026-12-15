import hashlib
import json
import os
import uuid
from datetime import datetime, timezone
import oracledb
import requests

SOURCE = "data-gouv-carburants"
ENDPOINT = (
    "https://tabular-api.data.gouv.fr"
    "/api/resources/edd67f5b-46d0-4663-9de9-e5db1c880160/data/"
)
DB = dict(
    user=os.getenv("DB_USER", "staging"),
    password=os.getenv("DB_PASSWORD", "staging"),
    dsn=os.getenv("DB_DSN", "localhost:1521/FREEPDB1"),
)

PRICE_FIELDS = [
    "Prix Gazole",
    "Prix SP95",
    "Prix E85",
    "Prix GPLc",
    "Prix E10",
    "Prix SP98",
]

DATE_FIELDS = [
    "Prix Gazole mis à jour le",
    "Prix SP95 mis à jour le",
    "Prix E85 mis à jour le",
    "Prix GPLc mis à jour le",
    "Prix E10 mis à jour le",
    "Prix SP98 mis à jour le",
]

RUPTURE_TYPE_FIELDS = [
    "Type rupture gazole",
    "Type rupture sp95",
    "Type rupture e10",
    "Type rupture sp98",
    "Type rupture sp95",
    "Type rupture e85",
    "Type rupture GPLc",
]

ALLOWED_RUPTURES = {"temporaire", "definitive"}


def _is_valid_iso_date(value: str) -> bool:
    try:
        datetime.fromisoformat(value)
        return True
    except (ValueError, TypeError):
        return False


def validate_item(item: dict) -> list[str]:
    """Retourne la liste des raisons de rejet (vide si l'objet est valide)."""
    reasons: list[str] = []

    # 1. Champs obligatoires
    station_id = item.get("id")
    cp = item.get("Code postal")
    if station_id is None or str(station_id).strip() == "":
        reasons.append("champ_obligatoire_manquant:id")
    if cp is None or str(cp).strip() == "":
        reasons.append("champ_obligatoire_manquant:Code postal")

    # 2 & 3. Type numérique et bornes sur les prix renseignés
    for field in PRICE_FIELDS:
        val = item.get(field)
        if val is None or val == "":
            continue
        try:
            price = float(val)
        except (ValueError, TypeError):
            reasons.append(f"type_invalide:{field}={val!r}")
            continue
        if not (0 < price < 10):
            reasons.append(f"borne_prix_invalide:{field}={price}")

    # 2b. Format de date sur les dates de mise à jour renseignées
    for field in DATE_FIELDS:
        dt_val = item.get(field)
        if dt_val is None or str(dt_val).strip() == "":
            continue
        if not _is_valid_iso_date(str(dt_val)):
            reasons.append(f"date_invalide:{field}={dt_val!r}")

    # 4. Valeurs permises sur les types de rupture
    for field in RUPTURE_TYPE_FIELDS:
        rup = item.get(field)
        if rup is None or str(rup).strip() == "":
            continue
        if str(rup).strip().lower() not in ALLOWED_RUPTURES:
            reasons.append(f"valeur_rupture_interdite:{field}={rup!r}")

    return reasons


def fetch_items(limit: int = 20) -> list[dict]:
    resp = requests.get(ENDPOINT, timeout=15)
    resp.raise_for_status()
    data = resp.json()
    if isinstance(data, list):
        return data[:limit]
    if isinstance(data, dict) and isinstance(data.get("data"), list):
        return data["data"][:limit]
    raise ValueError("Format de réponse API inattendu")


def process_items(items: list[dict], run_id: str) -> tuple[int, int, int]:
    inserted_valid = 0
    duplicates = 0
    rejected = 0

    with oracledb.connect(**DB) as conn:
        with conn.cursor() as cur:
            for item in items:
                reasons = validate_item(item)
                raw_json = json.dumps(item, sort_keys=True, ensure_ascii=False)
                ext_id = (
                    str(item["id"])
                    if item.get("id") is not None and str(item.get("id")).strip() != ""
                    else None
                )

                if reasons:
                    cur.execute(
                        """
                        INSERT INTO carburants_rejets (
                            source, endpoint, external_id, run_id, raison_rejet, payload
                        )
                        VALUES (:1, :2, :3, :4, :5, :6)
                        """,
                        [
                            SOURCE,
                            ENDPOINT,
                            ext_id,
                            run_id,
                            " | ".join(reasons),
                            raw_json,
                        ],
                    )
                    rejected += 1
                else:
                    payload_hash = hashlib.sha256(raw_json.encode("utf-8")).hexdigest()
                    try:
                        cur.execute(
                            """
                            INSERT INTO carburants_raw (
                                source, endpoint, external_id, run_id, payload, payload_hash
                            )
                            VALUES (:1, :2, :3, :4, :5, :6)
                            """,
                            [
                                SOURCE,
                                ENDPOINT,
                                ext_id,
                                run_id,
                                raw_json,
                                payload_hash,
                            ],
                        )
                        inserted_valid += 1
                    except oracledb.IntegrityError as exc:
                        if "ORA-00001" in str(exc):
                            duplicates += 1
                        else:
                            raise
        conn.commit()

    return inserted_valid, duplicates, rejected


def build_test_batch() -> list[dict]:
    """Ajoute quelques fausses données pour prouver le routage vers carburants_rejets."""
    sample = fetch_items(limit=3)
    bad_price = dict(sample[0], id=99000001, **{"Prix Gazole": -1.5})
    missing_id = dict(sample[1], id=None)
    bad_date = dict(
        sample[2], id=99000003, **{"Prix Gazole mis à jour le": "15/12/2026"}
    )
    bad_rupture = dict(
        sample[0], id=99000004, **{"Type rupture gazole": "inconnue_xyz"}
    )
    return sample + [bad_price, missing_id, bad_date, bad_rupture]


if __name__ == "__main__":
    run_id = f"{datetime.now(timezone.utc):%Y%m%dT%H%M%S}-{uuid.uuid4().hex[:8]}"
    batch = build_test_batch()
    ok, dup, rej = process_items(batch, run_id)
    print(
        f"run={run_id} -> valides_inseres={ok}, doublons={dup}, rejetes={rej}"
    )