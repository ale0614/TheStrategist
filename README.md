# F1 Race Strategist — ML-Powered Race Strategy Simulator

## Project Objective

The goal of this project is to develop a machine learning-powered Formula 1 race strategy simulator that evaluates different racing scenarios and helps identify optimal race strategies.

By combining historical Formula 1 data, lap-time prediction, and race simulation, the system aims to estimate how strategic decisions affect overall race performance.

The project is designed to eventually allow users to:

- **Predict lap times** based on driver, circuit, tyre compound, tyre degradation, and race conditions.
- **Simulate race strategies**, including different tyre selections, stint lengths, and pit-stop timings.
- **Compare strategies**, such as one-stop versus two-stop approaches, to estimate total race time.
- **Evaluate race scenarios**, including Safety Cars, Virtual Safety Cars, weather changes, and race interruptions.
- **Identify promising strategies** by comparing simulated outcomes and evaluating trade-offs.

## Current Development Stage

The project is currently in **Phase 1: Lap-Time Prediction**.

A supervised machine learning model has been developed using FastF1 data from the 2022–2024 Formula 1 seasons.

The model is trained on 2022–2023 data and evaluated on the 2024 season, achieving a mean absolute error (MAE) of **2.78 seconds**.

This model will serve as the predictive component of the future race strategy simulator.

## Project Structure
```
F1Prediction/
├── src/
│   ├── main.py                   # Pipeline entry point: pulls + cleans 2022–2025 and saves the CSV
│   ├── data/
│   │   ├── pull_data.py          # Downloads every race of a season with FastF1 (laps, weather, total laps)
│   │   ├── clean_data.py         # Keeps only representative laps (green flag, no pit in/out, no lap 1, no red-flag restarts)
│   │   ├── race_events.py        # Red-flag detection and dry / mixed / wet race classification
│   │   └── fuel.py               # Fuel-weight correction of lap times
│   ├── models/
│   │   └── GradientBoosting.py   # Trains the lap-time model, validates on 2024, tests on 2025, compares with baselines
│   └── plots/
│       ├── degradation.py        # Predicted tyre degradation curves per compound
│       ├── Simulation_VS_Real.py # Actual vs predicted lap times for one driver and race
│       └── *.png                 # Generated charts (used in this README)
├── notebooks/
│   ├── validate_red_flag.py      # Checks the red-flag rule race by race
│   └── checks/                   # One-off experiments and data checks (not part of the pipeline)
│       ├── compound_check.py     # Does each compound really degrade differently?
│       ├── checking.py           # First look at FastF1 lap data (Monaco 2024)
│       ├── saopaulo_restart.py   # Race-control messages / standing restart in São Paulo 2024
│       ├── suzuka_restart.py     # Same investigation for the Japan 2024 red flag
│       ├── telemetry_test.py     # Telemetry and driver-comparison feature tests
│       └── test_weather.py       # Loads weather data for the most recent race
├── notes/
│   └── apuntes.txt               # Personal working notes and to-do list
├── data/                         # Generated data (ignored by git): data/cleaned/all_laps_2022_2023_2024_2025.csv
└── requirements.txt
```

### Data flow

```mermaid
flowchart TD
    A[FastF1 API] --> B[pull_data.py<br/>laps + weather, 2022–2025]
    R[race_events.py<br/>red-flag detection] --> C
    B --> C[clean_data.py<br/>keep representative laps]
    C --> D[(all_laps_2022_2023_2024_2025.csv)]
    D --> W[race_events.py<br/>keep dry races only]
    W --> F[fuel.py<br/>fuel correction]
    F --> G[GradientBoosting.py<br/>train 2022–23, validate 2024, test 2025]
    G --> K[Comparison with baselines]
    G --> P1[degradation.py]
    G --> P2[Simulation_VS_Real.py]
    P1 --> I[src/plots/]
    P2 --> I
    G -.-> S[Strategy simulator<br/>Phase 2]
```

### How to run

```bash
pip install -r requirements.txt
python src/main.py                  # build the dataset (slow the first time, FastF1 caches to notebooks/cache)
python src/models/GradientBoosting.py   # train and evaluate the model
```

## Development Roadmap

**Phase 1 — Lap-Time Prediction (Finished)**
The model predicts how much slower or faster each lap is than the driver's typical lap in that race (`RelativeLapTime`), which isolates the effect of tyre age and fuel. It uses FastF1 data from 92 races (2022–2025), keeping only dry races (under 5% wet laps).

| Setup | Train | Evaluate | MAE | vs. circuit + compound baseline |
|---|---|---|---|---|
| Validation | 2022–2023 | 2024 | 0.58 s | 28% better |
| Final test | 2022–2024 | 2025 | 0.55 s | 31% better |

Train MAE is 0.50 s against 0.55 s on 2025, so the model is not overfitting.

## Charts
### Tyre degradation
![Predicted tyre degradation per compound](src/plots/degradation_curves.png)


## Simulation VS Real
![Actual vs predicted lap times, VER Bahrain 2024](src/plots/simulation_vs_real.png)

**Phase 2 — Race Strategy Simulation (In progress)**

    - Fuel correction: each lap time is corrected for fuel weight: `(105 kg − 1 kg reserve) / race laps` burned per lap, at 0.03 s per kg. Validation MAE improved from 0.581 s to 0.534 s, and tyre age became the most important feature (0.48) instead of lap number (0.75 → 0.22).
    - Tested and rejected: track temperature (worse on 2024), deeper trees `max_depth=5` (overfitting: validation 0.549 s).
    - Compound check: on average SOFT is ~0.27 s faster than HARD when new and degrades ~0.014 s/lap faster, but race by race the difference is inconsistent, so the model only partly separates compounds.

### Phase 2 to-do
    - Model as functions (save with joblib)
    - Race data per circuit (pit loss, max laps per compound, tyre rules)
    - Simulate one strategy (Bahrain first)
    - Check whether it picks sensible tyres. If it always picks HARD or does something odd, add the real compound C1–C5 (C6 in 2025) using a manual table of Pirelli compounds for dry races.
    - Try all 1-stop and 2-stop variations and pick the fastest
    - Compare with real 2025 strategies
    - Charts and README update


**Phase 3 — Dynamic Race Scenarios**

    - Incorporate Safety Car and Virtual Safety Car conditions.
    - Model weather changes and race interruptions.
    - Evaluate how unexpected events influence strategy decisions.

**Phase 4 — Interactive Application**

    - Build a Streamlit dashboard: choose a race and driver, and see the predicted lap times and the best strategies.
    - Let users test their own strategy (compounds and pit laps) and add Safety Car scenarios.
    - Publish it online with a public link.