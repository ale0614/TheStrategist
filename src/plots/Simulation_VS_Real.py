import os
import runpy
import matplotlib.pyplot as plt
from sklearn.metrics import mean_absolute_error

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PLOTS_DIR = os.path.dirname(os.path.abspath(__file__))

# Two series, fixed colors; the legend names them
ACTUAL_COLOR = '#257de0'
PREDICTED_COLOR = '#f47230'
TEXT = '#191919'
MUTED = '#666666'


def style_axes(ax, title, xlabel, ylabel):
    ax.set_title(title, loc='left', color=TEXT, fontsize=12, pad=20)
    ax.set_xlabel(xlabel, color=MUTED)
    ax.set_ylabel(ylabel, color=MUTED)
    ax.grid(axis='y', color='#e6e6e6', linewidth=0.8)
    ax.spines[['top', 'right']].set_visible(False)
    ax.spines[['left', 'bottom']].set_color('#cccccc')
    ax.tick_params(colors=MUTED)

# Run the model script and grab what it creates (temporary, until the model is in functions)
g = runpy.run_path(os.path.join(PROJECT_ROOT, 'src', 'models', 'GradientBoosting.py'))
model, preprocessor, clean_laps = g['model'], g['preprocessor'], g['clean_laps']
FEATURES = ['TyreLife', 'LapNumber', 'Stint', 'Compound', 'Driver', 'Location']


# 2. One driver, one race: real lap times (dots) vs model (line), pit stops as dashed lines
def plot_race(season=2024, location='Sakhir', driver='VER'):
    race = clean_laps[(clean_laps['Season'] == season) &
                      (clean_laps['Location'] == location) &
                      (clean_laps['Driver'] == driver)].sort_values('LapNumber').copy()
    if race.empty:
        print(f"No clean laps for {driver} at {location} {season}")
        return

    race['Predicted'] = model.predict(preprocessor.transform(race[FEATURES]))
    mae = mean_absolute_error(race['RelativeLapTime'], race['Predicted'])

    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.scatter(race['LapNumber'], race['RelativeLapTime'], s=18, color=ACTUAL_COLOR, label='Actual', zorder=3)

    for i, (stint, laps) in enumerate(race.groupby('Stint')):
        # One line per stint, so the line breaks at each pit stop
        ax.plot(laps['LapNumber'], laps['Predicted'], color=PREDICTED_COLOR, linewidth=2,
                label='Predicted' if i == 0 else None)
        # Compound name above each stint
        ax.text(laps['LapNumber'].iloc[0], 1.01, laps['Compound'].iloc[0].title(),
                transform=ax.get_xaxis_transform(), color=MUTED, fontsize=9)
        if i > 0:
            ax.axvline(laps['LapNumber'].iloc[0] - 1, color=MUTED, linestyle='--', linewidth=1)

    style_axes(ax, f'Actual vs predicted — {driver}, {location} {season} (MAE {mae:.2f} s)',
               'Lap', 'Lap time vs. typical lap (s)')
    ax.legend(frameon=False, loc='lower right')
    fig.tight_layout()
    fig.savefig(os.path.join(PLOTS_DIR, 'simulation_vs_real.png'), dpi=150)
    print(f"{driver} {location} {season}: MAE {mae:.2f} s over {len(race)} laps")


if __name__ == '__main__':
    plot_race()
