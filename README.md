# Agentic AI Energy-Saving Advisor

## 1. What It Does

This project is an AI-based energy-saving advisor using the UK Smart Meters in London dataset. It combines machine learning, anomaly detection and a locally running large language model to help users understand household electricity consumption.

The application can:
- Forecast daily household electricity consumption.
- Identify unusual electricity usage.
- Find lower-carbon times to use electricity using the NESO Carbon Intensity API.
- Answer questions about household energy use in plain English.
- Display forecasts, unusual usage and carbon information through a Streamlit dashboard.

## 2. Requirements

The following software is required:

- Python 3.14
- Ollama
- Llama 3.2 model
- Git

The Python dependencies are listed in `requirements.txt`.

An internet connection is also required to retrieve live carbon intensity information from the NESO API. If NESO cannot be reached, the application uses the cached information stored in `carbon_cache.json`, when available.

## 3. Setup

### 3.1 Clone the Repository

```bash
git clone https://github.com/Krishna12-Mel/energy-advisor-agent.git
cd energy-advisor-agent
```

### 3.2 Create and Activate a Virtual Environment

```bash
python3.14 -m venv .venv
source .venv/bin/activate
```

### 3.3 Install the Dependencies

```bash
pip install -r requirements.txt
```

### 3.4 Install and Prepare Ollama

Install Ollama, then download Llama 3.2:

```bash
ollama pull llama3.2
```

Make sure Ollama is running before starting the application.

### 3.5 Download and Prepare the Dataset

Download the **Smart meters in London** dataset from Kaggle:

https://www.kaggle.com/datasets/jeanmidev/smart-meters-in-london

Extract the downloaded files into the project's `data/raw/` directory. The raw data should include the daily dataset blocks, household information, daily weather data, UK bank holidays and `acorn_details.csv`.

The raw dataset is not included in this GitHub repository.

Run notebooks `02_prepare`, `03_features`, `04_model`, `05_anomaly` and `06_demo_data` in that order to prepare the data and generate the files needed by the application. Notebook `01_eda` is used for the initial exploration of the dataset.

The demonstration CSV is created at:

`data/processed/demo.csv`

Make sure this file exists before starting the API.

## 4. How to Run the Project

Start the services in this order:

1. Start Ollama.
2. Start the FastAPI backend.
3. Start the AI agent in the Terminal or launch the Streamlit dashboard.

Use a separate Terminal window for each running service.

### 4.1 Start Ollama

Make sure Ollama is running and that the Llama 3.2 model has been downloaded.

If Ollama is not already running, start it with:

```bash
ollama serve
```

### 4.2 Start the API

Activate the virtual environment and run:

```bash
uvicorn src.api.main:app --reload --port 8000
```

The API should be available at:

`http://127.0.0.1:8000`

The API documentation and endpoint testing page is available at:

`http://127.0.0.1:8000/docs`

### 4.3 Run the AI Agent in the Terminal

Open another Terminal window, activate the virtual environment and run:

```bash
python src/agent/agent.py
```

The agent can answer questions using its forecast, anomaly detection and greenest-time tools.

### 4.4 Run the Dashboard

Open another Terminal window, activate the virtual environment and run:

```bash
streamlit run src/dashboard/app.py
```

Open the local address displayed in the Terminal to use the dashboard. Its chat box connects to the same AI agent that can also be run directly in the Terminal.

## 5. Project Structure

```text
energy-advisor-agent/
│
├── data/
│   ├── raw/                  # Original Kaggle files (git-ignored)
│   └── processed/            # Prepared CSV files (git-ignored)
│
├── models/                   # Trained model files (git-ignored)
│
├── notebooks/
│   ├── 01_eda.ipynb
│   ├── 02_prepare.ipynb
│   ├── 03_features.ipynb
│   ├── 04_model.ipynb
│   ├── 05_anomaly.ipynb
│   └── 06_demo_data.ipynb
│
├── src/
│   ├── api/
│   │   └── main.py
│   ├── agent/
│   │   └── agent.py
│   └── dashboard/
│       └── app.py
│
├── docs/
│   ├── figures/
│   └── results_forecasting.csv
│
├── requirements.txt
├── README.md
└── .gitignore
```

The `notebooks` directory contains the data exploration, preparation, feature engineering, forecasting, anomaly detection and demonstration data work. The `src` directory contains the API, AI agent and dashboard.

The raw data, processed CSV files and trained models are excluded from GitHub through `.gitignore`.

## 6. Data Source

The project uses the **Smart meters in London** dataset, available on Kaggle:

https://www.kaggle.com/datasets/jeanmidev/smart-meters-in-london

The smart meter readings originate from the UK Power Networks Low Carbon London trial. The Kaggle dataset also provides supporting files, including daily weather information, UK bank holidays and ACORN classification details.

The original and processed data files are not included in this repository. Users must download the dataset from Kaggle and extract it into `data/raw/` before running the preparation notebooks.

The application also connects to the NESO Carbon Intensity API for carbon intensity information. If the service is unavailable, the application can use the cached data in `carbon_cache.json`.