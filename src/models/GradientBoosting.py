import os
import sys
import numpy as np
import pandas as pd
from sklearn.preprocessing import OneHotEncoder
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error
from sklearn.compose import ColumnTransformer

RUN=False
pd.set_option('display.max_columns', None)
pd.set_option('display.width', 200)

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(PROJECT_ROOT, 'src'))
from data.race_events import weather_situations
from data.fuel import gasoline_equation

clean_laps = pd.read_csv(os.path.join(PROJECT_ROOT, 'data', 'cleaned', 'all_laps_2022_2023_2024_2025.csv'))

#Just cleaned laps
print("Laps before weather filter:", len(clean_laps))
clean_laps = weather_situations(clean_laps)
print(clean_laps.groupby(['Season', 'EventName'])['RaceWeather'].first().value_counts())
print(clean_laps[clean_laps['RaceWeather'] != 'DRY'].groupby(['Season', 'EventName'])['IsWetLap'].mean().sort_values(ascending=False).round(2))

clean_laps['FuelCorrectedTime']=gasoline_equation(clean_laps)
#clean_laps = clean_laps[clean_laps['RaceWeather'] != 'WET']   # drop wet races
#clean_laps = clean_laps[~clean_laps['IsWetLap']]              # drop wet laps from MIXED races
clean_laps = clean_laps[clean_laps['RaceWeather'] == 'DRY']
clean_laps = clean_laps[~clean_laps['IsWetLap']]   # keep only dry laps
print("Laps after weather filter:", len(clean_laps))

clean_laps['DriverRaceMedian']= clean_laps.groupby(['Season','EventName', 'Driver'])['FuelCorrectedTime'].transform('median')
clean_laps['RelativeLapTime'] = clean_laps['FuelCorrectedTime'] - clean_laps['DriverRaceMedian']


X=clean_laps[['TyreLife', 'LapNumber', 'Stint', 'Compound', 'Driver', 'Location']]
Y=clean_laps['RelativeLapTime']

train=clean_laps['Season']<= 2023
val=clean_laps['Season']== 2024
test=clean_laps['Season']== 2025

x_train, y_train = X[train], Y[train]
x_val, y_val = X[val], Y[val]
x_test, y_test = X[test], Y[test]
#Tranform the ones that have words instead of numbers
#USE OneHotencoder
if RUN:
    # final:    learn 2022–24, measure on 2025
    #Model learns
    x_fit, y_fit= X[train|val], Y[train |val]
    #To eval how the model learn
    x_eval, y_eval=x_test, y_test
else:
    #practice: learn 2022–23, measure on 2024
    x_fit, y_fit = x_train, y_train
    x_eval, y_eval = x_val, y_val

categorical=['Driver', 'Compound', 'Location']
numerical=['LapNumber', 'TyreLife', 'Stint']
#y is the thing im trying to predict
#x the thing i use to predict
preprocessor=ColumnTransformer(
    transformers=[
        ('cat', OneHotEncoder(handle_unknown='ignore'), categorical),
        ('num', 'passthrough', numerical)

    ]
)
x_train_encoded = preprocessor.fit_transform(x_fit)
x_test_encoded = preprocessor.transform(x_eval)


model=GradientBoostingRegressor(max_depth=3)
model.fit(x_train_encoded, y_fit)
pred=model.predict(x_test_encoded) #answer

mae=mean_absolute_error(y_eval, pred) # average de mi error
rmse = np.sqrt(mean_squared_error(y_eval, pred)) #bigger mistakes
train_pred=model.predict(x_train_encoded)
train_mae=mean_absolute_error(y_fit, train_pred)


# Baseline: always guess the circuit's average lap time from training seasons
circuit_avg = y_fit.groupby(x_fit['Location']).mean()
baseline_pred = x_eval['Location'].map(circuit_avg).fillna(y_fit.mean())
baseline_mae = mean_absolute_error(y_eval, baseline_pred)

# Harder baseline: average for that circuit and tyre compound
cc_avg = y_fit.groupby([x_fit['Location'], x_fit['Compound']]).mean()
cc_pred = pd.Series(cc_avg.reindex(pd.MultiIndex.from_frame(x_eval[['Location', 'Compound']])).values, index=x_eval.index)
cc_pred = cc_pred.fillna(baseline_pred)
cc_mae = mean_absolute_error(y_eval, cc_pred)



results = x_eval.reset_index(drop=True).copy()

results['Actual'] = y_eval.reset_index(drop=True)
results['Predicted'] = pred
results['Error'] = abs(results['Actual'] - results['Predicted'])

train_circuits = set(x_fit['Location'].unique())
test_circuits = set(x_eval['Location'].unique())



#PRINT STATEMENTS
print("\nWORST 20 PREDICTIONS:")
print(
    results.sort_values('Error', ascending=False).head(20)
)

print("\nAVERAGE ERROR BY CIRCUIT:")
print(
    results.groupby('Location')['Error']
    .mean()
    .sort_values(ascending=False)
)

print("\nAVERAGE ERROR BY COMPOUND:")
print(
    results.groupby('Compound')['Error']
    .mean()
    .sort_values(ascending=False)
)
print("MAE:", mae)
#Needs to be lower than MAE or the model is overfitting
print("Train MAE:", train_mae)
print("RMSE:", rmse)
print("Baseline MAE (circuit average):", baseline_mae)
print("Improvement over baseline: {:.0%}".format(1 - mae / baseline_mae))
print("Baseline MAE (circuit + compound):", cc_mae)
print("Improvement over circuit + compound baseline: {:.0%}".format(1 - mae / cc_mae))
print(results.head(20))
print("Training rows:", len(x_fit))
print("Testing rows:", len(x_eval))



'''
A 2D table or matrix where every row is a separate data sample, and every column is an individual measurement
or characteristic
Divide your X and y into training sets 
to teach the model, and testing sets training sets (X_train, y_train)
testing sets (X_test, y_test) to check its accuracy later.

'''
