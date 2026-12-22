import os
import runpy
import pandas as pd
import matplotlib.pyplot as plt

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PLOTS_DIR = os.path.dirname(os.path.abspath(__file__))

# Colors: one per compound, fixed order. Names are written next to each line,
# so the chart doesn't depend on color alone.
COMPOUND_COLORS = {'SOFT': '#257de0', 'MEDIUM': '#f47230', 'HARD': '#00b894'}
TEXT = '#191919'
MUTED = '#666666'


def style_axes(ax, title, xlabel, ylabel):
    ax.set_title(title, loc='left', color=TEXT, fontsize=12)
    ax.set_xlabel(xlabel, color=MUTED)
    ax.set_ylabel(ylabel, color=MUTED)
    ax.grid(axis='y', color='#e6e6e6', linewidth=0.8)
    ax.spines[['top', 'right']].set_visible(False)
    ax.spines[['left', 'bottom']].set_color('#cccccc')
    ax.tick_params(colors=MUTED)

# Run the model script and grab what it creates (temporary, until the model is in functions)
g = runpy.run_path(os.path.join(PROJECT_ROOT, 'src', 'models', 'GradientBoosting.py'))
model, preprocessor, results = g['model'], g['preprocessor'], g['results']

# 1. Degradation curves: same race and lap, only tyre age changes
def plot_degradation(location='Sakhir', driver='VER', lap=30):
    ages = list(range(1, 31))
    fig, ax = plt.subplots(figsize=(8, 4.5))

    for compound, color in COMPOUND_COLORS.items():
        laps = pd.DataFrame({
            'TyreLife': ages, 'LapNumber': lap, 'Stint': 2,
            'Compound': compound, 'Driver': driver, 'Location': location,
        })
        pred = model.predict(preprocessor.transform(laps))
        ax.plot(ages, pred, color=color, linewidth=2, label=compound.title())
        ax.text(ages[-1] + 0.5, pred[-1], compound.title(), color=TEXT, va='center')

    style_axes(ax, f'Predicted tyre degradation — {location}','Tyre age (laps)', 'Lap time vs. typical lap (s)')
    ax.legend(frameon=False, loc='upper left')
    fig.tight_layout()
    fig.savefig(os.path.join(PLOTS_DIR, 'degradation_curves.png'), dpi=150)

if __name__ == '__main__':
    plot_degradation()
    