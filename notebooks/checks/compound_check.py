import os
import sys
import numpy as np
import pandas as pd

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(PROJECT_ROOT, 'src'))
from data.race_events import weather_situations
from data.fuel import gasoline_equation

laps = pd.read_csv(os.path.join(PROJECT_ROOT, 'data', 'cleaned', 'all_laps_2022_2023_2024_2025.csv'))

# Same preparation as the model
laps = weather_situations(laps)
laps = laps[(laps['RaceWeather'] == 'DRY') & (~laps['IsWetLap'])].copy()
laps['FuelCorrectedTime'] = gasoline_equation(laps)
median = laps.groupby(['Season', 'EventName', 'Driver'])['FuelCorrectedTime'].transform('median')
laps['RelativeLapTime'] = laps['FuelCorrectedTime'] - median

# Only the first 25 laps of a tyre, so every compound is compared on the same range
laps = laps[laps['TyreLife'] <= 25]

# One straight line per race and compound: time = intercept + slope * TyreLife
rows = []
for (season, location, compound), group in laps.groupby(['Season', 'Location', 'Compound']):
    if len(group) < 50:          # too few laps to trust the line
        continue
    slope, intercept = np.polyfit(group['TyreLife'], group['RelativeLapTime'], 1)
    rows.append({'Season': season, 'Location': location, 'Compound': compound,
                 'Slope': slope, 'Intercept': intercept, 'Laps': len(group)})
lines = pd.DataFrame(rows)

print("Typical degradation per compound (median across races):")
print(lines.groupby('Compound')[['Slope', 'Intercept']].median().round(3))

# Compare SOFT vs HARD inside the same race
wide = lines.pivot_table(index=['Season', 'Location'], columns='Compound', values='Slope').dropna(subset=['SOFT', 'HARD'])
share = (wide['SOFT'] > wide['HARD']).mean()
print(f"\nRaces with both SOFT and HARD: {len(wide)}")
print(f"SOFT degrades faster than HARD in {share:.0%} of them")
print(wide.round(3))