#!/usr/bin/env python3
"""Récupère les mesures du capteur NebuleAir (24 h et moyennes des 30 derniers jours) en JSON.

Usage : python3 scripts/fetch_capteur.py SORTIE.json
"""
import json
import sys
import urllib.request
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

SENSOR_ID = "nebuleair-144"
API = "https://api.aircarto.fr/capteurs/dataNebuleAir"
PARIS = ZoneInfo("Europe/Paris")
INSTALLED = datetime(2026, 12, 1, tzinfo=PARIS)  # mise en place du capteur
KEYS = ("pm1", "pm25", "pm10")
WINDOW_DAYS = 30


def value(raw):
    # L'API renvoie -1 ou null quand la mesure est absente.
    return raw if isinstance(raw, (int, float)) and raw >= 0 else None


def fetch(start):
    url = f"{API}?capteurID={SENSOR_ID}&start={start}&end=now&freq=1h&format=JSON"
    with urllib.request.urlopen(url, timeout=60) as response:
        rows = json.load(response)
    return [
        {"time": r["time"], **{k: value(r.get(k.upper())) for k in KEYS}}
        for r in rows if r.get("sensorId") == SENSOR_ID
    ]


def daily_means(hours, first, today):
    """Moyennes des jours terminés comptant au moins 18 heures de mesures (75 %)."""
    days = {}
    for h in hours:
        # Seules les heures pleines comptent (la dernière ligne est instantanée).
        if not h["time"].endswith(":00:00Z"):
            continue
        day = datetime.fromisoformat(h["time"].replace("Z", "+00:00")).astimezone(PARIS).date()
        if first <= day < today:
            days.setdefault(day, []).append(h)
    result = []
    for day, rows in sorted(days.items()):
        means = {}
        for k in KEYS:
            values = [r[k] for r in rows if r[k] is not None]
            means[k] = round(sum(values) / len(values), 1) if len(values) >= 18 else None
        if means["pm25"] is not None and means["pm10"] is not None:
            result.append({"date": day.isoformat(), **means})
    return result


def main(output):
    now = datetime.now(timezone.utc)
    # Fenêtre glissante : les 30 derniers jours terminés, heure de Paris.
    today = now.astimezone(PARIS).date()
    first = max(INSTALLED.date(), today - timedelta(days=WINDOW_DAYS))
    start = datetime(first.year, first.month, first.day, tzinfo=PARIS)
    history = fetch(start.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
    # Capteur hors ligne : on publie des listes vides, la page l'indiquera.
    data = {
        "sensor": SENSOR_ID,
        "fetched_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "measures": fetch("-24h"),
        "days": daily_means(history, first, today),
    }
    with open(output, "w", encoding="utf-8") as f:
        json.dump(data, f, separators=(",", ":"))
    print(f"{len(data['measures'])} mesures et {len(data['days'])} jours écrits dans {output}")


if __name__ == "__main__":
    main(sys.argv[1])
