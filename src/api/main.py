# Part A
from pathlib import Path
import pandas as pd
from fastapi import FastAPI, HTTPException

DATA_PATH = Path(__file__).resolve().parents[2] / "data" / "processed" / "demo.csv"
demo = pd.read_csv(DATA_PATH, parse_dates=["day"])

app = FastAPI(
    title="Energy Advisor API",
    description="Forecasts and unusual-usage checks for household electricity use.",
)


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
    row = demo[(demo["LCLid"] == household) & (demo["day"] == pd.to_datetime(date))]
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