#Stripping away weight loss to isolate true tire degradation and pace
#Fuel at start according to rules of 2022-2025
F_START=105
F_LOST=1
SECONDS_PER_KG = 0.03
def gasoline_equation(laps):
    #Fuel burn per lap
    fuel_per_lap=(F_START-F_LOST)/laps['Total_Laps']
    fuel_left=F_START- fuel_per_lap * laps['LapNumber']
    time_lost=fuel_left * SECONDS_PER_KG
    real_time=laps['LapTimeSeconds'] - time_lost

    return real_time
