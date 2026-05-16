from fastapi import FastAPI, HTTPException
from typing import List
import pandas as pd
import random
from predictor import predictor
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Real-Time Traffic Prediction API")

origins = [
    "http://localhost:5173",
    "http://localhost:5174",
    "http://localhost:5175",
    "http://127.0.0.1:5173",
    "http://127.0.0.1:5174",
    "http://127.0.0.1:5175",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load dataset once
df = pd.read_csv('metro_interstate_traffic_volume.csv')
df = df.replace([float('inf'), float('-inf')], 0).fillna(0)

# ─── Simulated Monitoring Stations Along I-94 ────────────────────────────────
# Each station represents a real location along the I-94 corridor in Minneapolis
STATIONS = [
    {
        "id": "S1",
        "name": "I-94 at St. Paul East",
        "location": "St. Paul, MN",
        "lat": 44.9537,
        "lng": -93.0900,
        "description": "Entry point into Minneapolis from St. Paul"
    },
    {
        "id": "S2",
        "name": "I-94 at Downtown Minneapolis",
        "location": "Minneapolis, MN",
        "lat": 44.9778,
        "lng": -93.2650,
        "description": "Central urban monitoring hub — highest congestion zone"
    },
    {
        "id": "S3",
        "name": "I-94 at Plymouth Interchange",
        "location": "Plymouth, MN",
        "lat": 44.9889,
        "lng": -93.3750,
        "description": "Suburban merge point feeding into the metro corridor"
    },
    {
        "id": "S4",
        "name": "I-94 at Minnetonka",
        "location": "Minnetonka, MN",
        "lat": 44.9667,
        "lng": -93.4800,
        "description": "Westbound exit corridor — outbound traffic peak zone"
    },
]

def get_random_slice(limit=48):
    max_index = len(df) - limit - 1
    start = random.randint(0, max_index)
    return df.iloc[start : start + limit]

@app.get("/")
def read_root():
    return {"message": "Real-Time Traffic Prediction API is running!"}

@app.get("/api/stations")
def get_all_stations():
    """
    Returns all monitoring stations with their current live traffic snapshot.
    Each station gets an independent random slice to simulate independent sensors.
    """
    result = []
    for station in STATIONS:
        snapshot = get_random_slice(limit=1)
        row = snapshot.iloc[0]
        volume = int(row['traffic_volume'])
        temp_c = round(row['temp'] - 273.15, 1)

        if volume < 2000:
            status = "clear"
        elif volume < 4500:
            status = "moderate"
        else:
            status = "heavy"

        result.append({
            **station,
            "traffic_volume": volume,
            "temp": temp_c,
            "status": status,
        })
    return result

@app.get("/api/traffic-history")
def get_history(station_id: str = "S1", limit: int = 48):
    """
    Returns traffic history for a specific station (simulated via random slice).
    """
    station = next((s for s in STATIONS if s["id"] == station_id), STATIONS[0])
    data_slice = get_random_slice(limit)
    data = []
    for _, row in data_slice.iterrows():
        data.append({
            "date_time": str(row.get("date_time", "")),
            "traffic_volume": int(row["traffic_volume"]),
            "temp": round(row["temp"] - 273.15, 1),
            "weather_main": row.get("weather_main", "Clear"),
            "station_id": station["id"],
            "station_name": station["name"],
        })
    return data

@app.post("/api/predict")
def predict_traffic(sequence: List[List[float]]):
    """
    Accepts 24 hours of data as a list of [volume, temp, hour, day, weather].
    Returns the AI prediction for the next hour.
    """
    if len(sequence) != 24:
        raise HTTPException(status_code=400, detail="Input must be exactly 24 hours of data.")
    
    predicted = predictor.predict(sequence)
    
    if predicted < 2000:
        status = "clear"
    elif predicted < 4500:
        status = "moderate"
    else:
        status = "heavy"

    return {
        "predicted_volume": round(predicted),
        "status": status,
        "message": {
            "clear": "Road is clear. No action needed.",
            "moderate": "Moderate traffic. Monitor closely.",
            "heavy": "Heavy congestion expected. Consider diversion."
        }[status]
    }

@app.get("/api/route-prediction")
def get_route_prediction(start_id: str, end_id: str):
    """
    Predicts traffic for all stations along the route from start to end.
    Stations are ordered along I-94 West: S1 → S2 → S3 → S4
    """
    station_order = ["S1", "S2", "S3", "S4"]
    
    if start_id not in station_order or end_id not in station_order:
        raise HTTPException(status_code=400, detail="Invalid station ID.")
    
    start_idx = station_order.index(start_id)
    end_idx   = station_order.index(end_id)
    
    if start_idx > end_idx:
        start_idx, end_idx = end_idx, start_idx

    route_station_ids = station_order[start_idx : end_idx + 1]
    route_stations    = [s for s in STATIONS if s["id"] in route_station_ids]

    results = []
    total_volume = 0

    for station in route_stations:
        # Get 24h of data for this station to run prediction
        data_slice = get_random_slice(limit=24)
        sequence = []
        for _, row in data_slice.iterrows():
            sequence.append([
                float(row["traffic_volume"]),
                float(row["temp"]),
                0.0, 0.0, 0.0
            ])

        predicted = predictor.predict(sequence)
        predicted_int = round(predicted)
        current_vol = int(get_random_slice(1).iloc[0]["traffic_volume"])
        temp_c = round(get_random_slice(1).iloc[0]["temp"] - 273.15, 1)

        if predicted_int < 2000:
            status = "clear"
        elif predicted_int < 4500:
            status = "moderate"
        else:
            status = "heavy"

        total_volume += predicted_int
        results.append({
            **station,
            "current_volume": current_vol,
            "predicted_volume": predicted_int,
            "temp": temp_c,
            "status": status,
        })

    avg_volume = total_volume // len(results)
    if avg_volume < 2000:
        overall = "clear"
    elif avg_volume < 4500:
        overall = "moderate"
    else:
        overall = "heavy"

    return {
        "start_station": next(s for s in STATIONS if s["id"] == start_id),
        "end_station":   next(s for s in STATIONS if s["id"] == end_id),
        "stations":      results,
        "overall_status": overall,
        "avg_predicted_volume": avg_volume,
        "total_stations": len(results),
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)
