import sys
from pathlib import Path

import pandas as pd
import requests
import streamlit as st

sys.path.append(str(Path(__file__).resolve().parents[1] / "agent"))
from agent import ask

API_URL = "http://127.0.0.1:8000"

st.set_page_config(page_title="Energy Advisor", page_icon="⚡", layout="wide")
st.title("⚡ Energy Advisor Agent")
st.caption("Forecasts and unusual days from my Random Forest and Isolation Forest, "
           "live grid carbon from NESO, explained by a local LLM agent.")

# Sidebar: choose a household
households = requests.get(f"{API_URL}/households").json()["households"]
household = st.sidebar.selectbox("Household", households)
st.sidebar.markdown("**Data:** Low Carbon London smart meters, test period Sep 2013 – Feb 2014")

# Household data from my API
usage = pd.DataFrame(requests.get(f"{API_URL}/usage", params={"household": household}).json()["days"])
usage["date"] = pd.to_datetime(usage["date"])
unusual = usage[usage["is_unusual"] == 1]

# Summary numbers
c1, c2, c3 = st.columns(3)
c1.metric("Average daily use", f"{usage['actual_kwh'].mean():.1f} kWh")
c2.metric("Average forecast error", f"{(usage['actual_kwh'] - usage['predicted_kwh']).abs().mean():.1f} kWh")
c3.metric("Unusual days found", len(unusual))

# Chart and unusual days side by side
left, right = st.columns([2, 1])
with left:
    st.subheader("Actual vs forecast daily use (kWh)")
    st.line_chart(usage.set_index("date")[["actual_kwh", "predicted_kwh"]])
with right:
    st.subheader("Unusual days")
    st.dataframe(unusual[["date", "actual_kwh", "predicted_kwh", "times_expected"]],
                 hide_index=True)

# Live carbon intensity
st.subheader("🌱 Greenest times to use electricity (next 24 hours)")
carbon = requests.get(f"{API_URL}/carbon").json()
if "greenest_times_utc" in carbon:
    slots = pd.DataFrame(carbon["greenest_times_utc"])[["rank", "uk_time", "forecast", "index"]]
    st.dataframe(slots.rename(columns={"rank": "Rank", "uk_time": "Time (UK)",
                                       "forecast": "gCO2/kWh", "index": "Level"}),
                 hide_index=True)
    st.caption(f"Source: {carbon['credit']} ({carbon['source']})")
else:
    st.info("Live carbon data is unavailable right now.")

# Chat with the agent
st.subheader("💬 Ask the advisor")
question = st.chat_input("e.g. Did this household have any unusual days?")
if question:
    st.chat_message("user").write(question)
    with st.spinner("The agent is choosing a tool..."):
        answer = ask(f"{question} (Household: {household})")
    st.chat_message("assistant").write(answer)