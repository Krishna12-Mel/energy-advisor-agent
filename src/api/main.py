# Part A
from pathlib import Path
import pandas as pd
from fastapi import FastAPI, HTTPException

import json
from datetime import datetime, timezone
import requests

from zoneinfo import ZoneInfo

DATA_PATH = Path(__file__).resolve().parents[2] / "data" / "processed" / "demo.csv"
demo = pd.read_csv(DATA_PATH, parse_dates=["day"])

app = FastAPI(
    title="Energy Advisor API",
    description="Forecasts and unusual-usage checks for household electricity use.",
)

UK = ZoneInfo("Europe/London")


def uk_time(t: str) -> str:
    return datetime.fromisoformat(t.replace("Z", "+00:00")).astimezone(UK).strftime("%a %d %b, %H:%M")


# Part B
@app.get("/")
def home():
    return {"message": "Energy Advisor API is running"}


@app.get("/households")
def list_households():
    return {"households": sorted(demo["LCLid"].unique().tolist())}

# Part C
@app.get("/forecast")
def forecast(household: str, date: str):
    try:
        day = pd.to_datetime(date, format="%Y-%m-%d")
    except ValueError:
        raise HTTPException(status_code=400, detail="Date must be in YYYY-MM-DD format, for example 2013-10-15")
    row = demo[(demo["LCLid"] == household) & (demo["day"] == day)]
    if row.empty:
        raise HTTPException(status_code=404, detail="No data for that household and date")
    r = row.iloc[0]
    return {
        "household": household,
        "date": date,
        "predicted_kwh": round(float(r["predicted"]), 2),
        "actual_kwh": round(float(r["energy_sum"]), 2),
        "difference_kwh": round(float(r["energy_sum"] - r["predicted"]), 2),
        "temperature_max_c": round(float(r["temperatureMax"]), 1),
    }


@app.get("/anomalies")
def anomalies(household: str):
    if household not in demo["LCLid"].values:
        raise HTTPException(status_code=404, detail="Unknown household")
    rows = demo[(demo["LCLid"] == household) & (demo["is_unusual"] == 1)]
    return {
        "household": household,
        "unusual_days": [
            {
                "date": d.strftime("%Y-%m-%d"),
                "weekday": d.strftime("%A"),
                "actual_kwh": round(float(a), 2),
                "predicted_kwh": round(float(p), 2),
                "times_expected": round(float(x), 2),
            }
            for d, a, p, x in zip(rows["day"], rows["energy_sum"], rows["predicted"], rows["ratio"])
        ],
    }


# Part D: full daily history for the dashboard
@app.get("/usage")
def usage(household: str):
    rows = demo[demo["LCLid"] == household]
    if rows.empty:
        raise HTTPException(status_code=404, detail="Unknown household")
    return {
        "household": household,
        "days": [
            {
                "date": d.strftime("%Y-%m-%d"),
                "actual_kwh": round(float(a), 2),
                "predicted_kwh": round(float(p), 2),
                "times_expected": round(float(x), 2),
                "is_unusual": int(u),
            }
            for d, a, p, x, u in zip(rows["day"], rows["energy_sum"], rows["predicted"],
                                     rows["ratio"], rows["is_unusual"])
        ],
    }


# Part E: live grid carbon intensity from NESO, with a saved fallback
CARBON_URL = "https://api.carbonintensity.org.uk/intensity/{start}/fw24h"
CACHE_PATH = DATA_PATH.parent / "carbon_cache.json"


@app.get("/carbon")
def carbon():
    start = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
    try:
        response = requests.get(CARBON_URL.format(start=start), timeout=10)
        response.raise_for_status()
        slots = response.json()["data"]
        CACHE_PATH.write_text(json.dumps(slots))
        source = "live"
    except requests.RequestException:
        if not CACHE_PATH.exists():
            raise HTTPException(status_code=503, detail="Carbon data unavailable")
        slots = json.loads(CACHE_PATH.read_text())
        source = "saved copy"
    slots = [s for s in slots if s["intensity"]["forecast"] is not None]
    greenest = sorted(slots, key=lambda s: s["intensity"]["forecast"])[:3]
    return {
        "source": source,
        "unit": "gCO2/kWh",
        "greenest_times_utc": [
            {"rank": i + 1, "uk_time": f"{uk_time(s['from'])} to {uk_time(s['to'])[-5:]}",
             "from": s["from"], "to": s["to"],
             "forecast": s["intensity"]["forecast"], "index": s["intensity"]["index"]}
            for i, s in enumerate(greenest)
        ],
        "credit": "Carbon Intensity API, NESO (CC BY 4.0)",
    }
