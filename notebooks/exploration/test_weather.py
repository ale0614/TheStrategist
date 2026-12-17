import os
import fastf1
import pandas as pd

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
cache_path = os.path.join(PROJECT_ROOT, 'notebooks', 'cache')
os.makedirs(cache_path, exist_ok=True)
fastf1.Cache.enable_cache(cache_path)

# Most recent completed race of the current season
schedule = fastf1.get_event_schedule(pd.Timestamp.now().year, include_testing=False)
past = schedule[schedule['Session5DateUtc'] < pd.Timestamp.now(tz='UTC').tz_localize(None)]
event = past.iloc[-1]
print(f"Loading weather for {event['EventDate'].year} {event['EventName']}")

session = fastf1.get_session(event['EventDate'].year, event['EventName'], 'R')
session.load(laps=False, telemetry=False, messages=False, weather=True)

weather = session.weather_data
print(weather.head(10).to_string())
print(f"\n{len(weather)} samples")
print(weather[['AirTemp', 'TrackTemp', 'Humidity', 'Pressure', 'WindSpeed']].describe().round(1).to_string())
print(f"\nRain during race: {weather['Rainfall'].any()}")
