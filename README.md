# DDoS Detection System

A prototype for DDoS traffic analysis with a Random Forest training pipeline,
live packet capture, threshold-based alerting, and a Streamlit dashboard.

## Project contents

- `prepare_dataset.py`, `clean_dataset.py`, and `split_dataset.py` prepare data.
- `train_model.py` trains and saves the Random Forest model.
- `capture/` and `detection/` capture packets and produce threshold alerts.
- `dashboard/` displays traffic logged by packet capture.
- `main.py` starts capture and the dashboard together.
- `datasets/processed/` contains the prepared and split data used by the model.
- `models/` contains the saved model and feature importance output.

The raw CIC-DDoS2019 archive and extracted CSVs are not included because they
are multi-gigabyte files and exceed GitHub's standard file-size limits. Obtain
the dataset separately and place its CSV files under
`datasets/CIC-DDoS2019/CSV-03-11/` before rerunning preparation. The generated
`data/traffic.csv` live capture log is also excluded.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

To start packet capture and the dashboard:

```bash
python main.py --interface <network-interface>
```

Packet capture requires elevated privileges. The dashboard is served at
`http://localhost:8501` by default.

## Model pipeline

Run the scripts from the project root in this order when rebuilding the model:

```bash
python prepare_dataset.py
python clean_dataset.py
python split_dataset.py
python train_model.py
```

The current live detector uses packet-count thresholds in `detection/analyzer.py`.
The saved Random Forest is trained from CIC flow-level features and is not yet
connected to the live packet-capture path.
