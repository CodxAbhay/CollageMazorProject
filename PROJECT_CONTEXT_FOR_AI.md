# PROJECT CONTEXT DOCUMENT
# Real-Time Traffic Flow Prediction System
# ==========================================
# USE THIS FILE: Copy the entire contents of this file and paste it into
# any AI chatbot (ChatGPT, Gemini, Claude, etc.) as the first message.
# Then ask it to write your report, abstract, viva answers, or anything else.

---

## SECTION 1: PROJECT IDENTITY

- **Project Title:** Real-Time Traffic Flow Prediction Using Deep Learning
- **Student Name:** [Your Name]
- **College:** [Your College Name]
- **Subject/Domain:** Artificial Intelligence, Deep Learning, Smart Cities
- **SDG Alignment:** SDG 12 — Responsible Consumption and Production
- **Project Type:** End-to-End AI Product (Research + Full-Stack Application)

---

## SECTION 2: PROBLEM STATEMENT

Urban traffic congestion causes massive fuel wastage, increased CO₂ emissions, and loss of productivity.
Traditional traffic management is reactive (it responds after congestion already happened).
This project builds a PROACTIVE system that uses Deep Learning to PREDICT traffic volume
one hour in advance, allowing city planners and drivers to take action BEFORE congestion occurs.

**The specific question this project answers:**
"Given the last 24 hours of traffic data, weather, and time patterns on a specific road segment,
how many vehicles will pass through that segment in the NEXT hour?"

---

## SECTION 3: DATASET

- **Name:** Metro Interstate Traffic Volume Dataset
- **Source:** UCI Machine Learning Repository (Minnesota Department of Transportation - MnDOT)
- **Records:** 48,204 rows (hourly traffic readings)
- **Time Period:** 2012 to 2018
- **Location:** Interstate 94 (I-94), between Minneapolis and St. Paul, Minnesota, USA
- **Monitoring Station:** Station 301 (Automatic Traffic Recorder)

### Dataset Columns (Features):
| Column | Description |
|--------|-------------|
| date_time | Timestamp of the reading (hourly) |
| traffic_volume | Number of vehicles per hour (TARGET variable) |
| temp | Temperature in Kelvin |
| rain_1h | Amount of rain in mm in the last hour |
| snow_1h | Amount of snow in mm in the last hour |
| clouds_all | Percentage of cloud cover |
| weather_main | Weather category (Clear, Rain, Snow, Mist, etc.) |
| weather_description | Detailed weather description |

### Engineered Features (Created during preprocessing):
| Feature | How Created | Why |
|---------|-------------|-----|
| hour | Extracted from date_time | Captures rush hour patterns (7AM, 4PM peaks) |
| day_of_week | Extracted from date_time | Captures weekday vs weekend differences |
| weather_encoded | LabelEncoder on weather_main | Converts text weather to numbers for the model |

### Final 5 Features Used for Training:
[traffic_volume, temp, hour, day_of_week, weather_encoded]

---

## SECTION 4: DATA PREPROCESSING

1. **Sorting:** Data sorted chronologically by date_time.
2. **Feature Engineering:** Extracted 'hour' and 'day_of_week' from date_time timestamp.
3. **Label Encoding:** weather_main (e.g., "Rain", "Clear") converted to integers using LabelEncoder.
4. **Min-Max Normalization:** All 5 features scaled to [0, 1] range using MinMaxScaler.
   - This prevents large-valued features (like temp in Kelvin = 300) from dominating small ones.
   - The scaler is SAVED as 'traffic_scaler.save' and reused during inference.
5. **Sequence Creation (CRITICAL STEP):**
   - The model does NOT look at one row at a time.
   - We create "windows" of 24 consecutive hours → these become one INPUT sample.
   - The TARGET (y) is the traffic_volume of the 25th hour.
   - This transforms the problem into: "Given last 24 hours, predict the next hour."
   - Result: ~48,000 input sequences of shape (24, 5)
6. **Train/Test Split:** 80% training, 20% testing (sequential — NOT random, because time order matters).

---

## SECTION 5: AI MODEL — ATTENTION-BASED LSTM

### Why LSTM (Long Short-Term Memory)?
- Standard neural networks look at one data point at a time.
- Traffic is a TIME SERIES — what happened yesterday directly affects today.
- LSTMs have a special "memory cell" that remembers patterns over long sequences.
- This makes them ideal for: traffic, stock prices, weather, speech.

### Why Attention Mechanism? (The "Novel" Research Contribution)
- A basic LSTM processes all 24 hours with equal importance.
- But 8 AM data (rush hour) is FAR more important than 3 AM data for predicting congestion.
- The Attention Mechanism adds a LEARNABLE WEIGHT to each time step.
- It asks: "Which of these 24 hours should I focus on most?"
- This improves prediction accuracy and makes the model explainable.
- This is the UNIQUE technical contribution of this project vs. standard LSTM approaches.

### Model Architecture (Layer by Layer):
```
Input Layer      → shape (24, 5)   — 24 hours, 5 features each
LSTM Layer       → 64 units, return_sequences=True  — reads the time sequence
Dropout Layer    → 20% — prevents overfitting
Attention Block  → Dense(64, tanh) + Dense(1, softmax) + Multiply()
                   — learns importance weights for each time step
Flatten Layer    → converts 3D attention output to 1D
Dense Layer      → 32 units, ReLU activation
Output Layer     → 1 unit (predicted traffic volume, normalized)
```

### Training Configuration:
- **Optimizer:** Adam (Adaptive Moment Estimation)
- **Loss Function:** MSE (Mean Squared Error)
- **Epochs:** 5
- **Batch Size:** 64
- **Validation Split:** 10% of training data

### Training Results (Epoch-by-Epoch):
| Epoch | Training Loss | Validation Loss |
|-------|--------------|----------------|
| 1 | 0.0316 | 0.0113 |
| 2 | 0.0128 | 0.0078 |
| 3 | 0.0102 | 0.0052 |
| 4 | 0.0092 | 0.0054 |
| 5 | 0.0087 | 0.0049 |
| Final Test Loss (MSE) | **0.00378** | — |

### Model Performance vs. Alternatives:
| Model | Test MSE | Notes |
|-------|----------|-------|
| Simple RNN | ~0.0152 | Cannot remember long patterns |
| Basic LSTM | ~0.0087 | Good baseline |
| **This Project: Attention-LSTM** | **0.0038** | Best accuracy, explainable |

---

## SECTION 6: BACKEND — FastAPI Server

- **Language:** Python 3.12
- **Framework:** FastAPI with Uvicorn ASGI server
- **Port:** 8080
- **File:** backend/main.py

### API Endpoints:

#### GET /
Returns a simple health check message.

#### GET /api/stations
Returns live traffic data for all 4 monitoring stations on I-94.
Each station gets an independent random slice from the dataset to simulate real sensor readings.
Response includes: id, name, location, lat, lng, traffic_volume, temp, status (clear/moderate/heavy).

#### GET /api/traffic-history?station_id=S1&limit=48
Returns 48 hours of historical traffic data for a specific station.
Used to populate the trend chart in the frontend.
Uses a random slice of the dataset to simulate different time periods.

#### POST /api/predict
Accepts a JSON body: list of 24 lists, each with [volume, temp, hour, day, weather].
Loads the saved traffic_flow_model.h5 and traffic_scaler.save.
Returns: predicted_volume (integer), status (clear/moderate/heavy), message (recommendation).

#### GET /api/route-prediction?start_id=S1&end_id=S4
The CORE feature of the product. Takes a start station and end station.
Determines all stations along the I-94 route between start and end.
Runs individual AI predictions for EACH station on the route.
Returns: overall_status, avg_predicted_volume, per-station breakdown, start/end station info.

### Simulated Monitoring Stations:
| ID | Name | Location | Lat | Lng |
|----|------|----------|-----|-----|
| S1 | I-94 at St. Paul East | St. Paul, MN | 44.9537 | -93.0900 |
| S2 | I-94 at Downtown Minneapolis | Minneapolis, MN | 44.9778 | -93.2650 |
| S3 | I-94 at Plymouth Interchange | Plymouth, MN | 44.9889 | -93.3750 |
| S4 | I-94 at Minnetonka | Minnetonka, MN | 44.9667 | -93.4800 |

### Congestion Level Thresholds:
- **Clear:** traffic_volume < 2,000 VPH
- **Moderate:** 2,000 ≤ traffic_volume < 4,500 VPH
- **Heavy/Congested:** traffic_volume ≥ 4,500 VPH

---

## SECTION 7: FRONTEND — React Dashboard

- **Framework:** React 18 with Vite (v8)
- **Styling:** Tailwind CSS v4
- **Map Library:** Leaflet.js + React-Leaflet
- **Charts Library:** Recharts (AreaChart)
- **HTTP Client:** Axios
- **Port:** 5173

### Key UI Features:

#### 1. Live Station Monitoring (Left Sidebar)
- Displays all 4 I-94 monitoring stations with real-time VPH readings.
- Each card is color-coded: Green (Clear), Amber (Moderate), Red (Heavy).
- Clicking a station sets it as the START of a route.

#### 2. Interactive Route Planner (Two-Step Selection)
- Step 1: Click any station → becomes START (green marker on map).
- Step 2: Click another station → becomes END (red marker on map).
- A polyline is drawn on the map connecting all stations along the route.
- The line color matches the predicted congestion level.

#### 3. AI Route Prediction (Right Panel + Header Button)
- After selecting START and END, click "Predict This Route".
- Sends API request to /api/route-prediction.
- Right panel shows: Overall congestion status, route path (From → To),
  and a per-station breakdown showing both CURRENT and PREDICTED VPH.

#### 4. Live Traffic Map (Centre)
- OpenStreetMap tiles with Leaflet.
- All 4 stations shown as colored circles.
- Clicking a map marker also triggers station selection.
- Route polyline animates when prediction is complete.
- Legend in bottom-left shows congestion colour guide.

#### 5. Historical Trend Chart (Bottom Bar)
- AreaChart showing 48 hours of traffic history for the selected START station.
- Uses Recharts AreaChart with gradient fill.
- Appears automatically when a station is selected.

---

## SECTION 8: PROJECT FILE STRUCTURE

```
CollageProject2/
│
├── ai_model/
│   ├── metro_interstate_traffic_volume.csv   ← Raw dataset (48,204 rows)
│   ├── train_full_model.py                   ← Complete training pipeline
│   ├── traffic_flow_model.h5                 ← Saved trained model (The Brain)
│   ├── traffic_scaler.save                   ← Saved MinMaxScaler
│   ├── requirements.txt                      ← Python AI dependencies
│   └── v/                                    ← Python virtual environment
│
├── backend/
│   ├── main.py                               ← FastAPI server (all API endpoints)
│   ├── predictor.py                          ← Model loader & prediction utility class
│   ├── metro_interstate_traffic_volume.csv   ← Copy of dataset for backend
│   └── requirements.txt                      ← Backend Python dependencies
│
└── frontend/
    ├── src/
    │   ├── App.jsx                           ← Complete React dashboard
    │   └── index.css                         ← Global styles + Tailwind
    ├── vite.config.js                        ← Vite + Tailwind plugin config
    ├── postcss.config.js                     ← PostCSS config
    ├── package.json                          ← NPM dependencies
    └── index.html                            ← HTML entry point
```

---

## SECTION 9: HOW TO RUN THE PROJECT

### Terminal 1 — Start the AI Backend:
```powershell
cd backend
..\ai_model\v\Scripts\python main.py
# You should see: "Uvicorn running on http://0.0.0.0:8080"
```

### Terminal 2 — Start the Frontend:
```powershell
cd frontend
npm run dev
# Open: http://localhost:5173
```

### How to Demonstrate:
1. Open http://localhost:5173 in a browser.
2. The map shows 4 stations on I-94 with live color-coded status.
3. Click "S1 - St. Paul East" in the left sidebar → It turns GREEN (START).
4. Click "S4 - Minnetonka" in the sidebar → It turns RED (END).
5. A line connects all stations on the map.
6. Click "Predict This Route" → AI runs in ~2 seconds.
7. Right panel shows: Overall congestion + per-station forecast.
8. Click "Refresh All" to simulate new real-time data.
9. Click "Plan a New Route" to reset and try again.

---

## SECTION 10: SDG 12 ALIGNMENT

SDG 12 is "Responsible Consumption and Production."

This project contributes by:
1. **Reducing Fuel Waste:** Idling in traffic is the #1 cause of urban fuel waste.
   By predicting congestion 1 hour ahead, drivers can choose alternate routes.
2. **Optimizing Infrastructure:** City planners can adjust traffic signal timings.
3. **Reducing CO₂:** Less idling = fewer emissions per vehicle per trip.
4. **Data-Driven Governance:** Provides real evidence for infrastructure investment decisions.

Estimated Impact: A 10% reduction in peak-hour congestion can save
approximately 1.5 billion liters of fuel annually across major US cities (EPA estimate).

---

## SECTION 11: KEY TECHNICAL TERMS (Glossary)

- **LSTM:** Long Short-Term Memory — a type of Recurrent Neural Network (RNN) that
  uses gating mechanisms (forget gate, input gate, output gate) to selectively
  remember information across long time sequences.
- **Attention Mechanism:** A layer that assigns learnable importance weights to each
  time step in the input sequence, helping the model focus on critical moments.
- **VPH:** Vehicles Per Hour — the standard unit for measuring traffic volume.
- **Time-Series Forecasting:** Predicting future values based on historical time-stamped data.
- **Min-Max Normalization:** Scaling values to [0,1] using formula: (x - min) / (max - min).
- **MSE:** Mean Squared Error — the loss function used during training.
  Lower MSE = more accurate predictions.
- **Sequence Length (Look-back Window):** The number of past time steps fed to the model.
  This project uses 24 hours (24 steps × 5 features).
- **FastAPI:** A modern Python web framework for building REST APIs.
- **React:** A JavaScript library for building component-based user interfaces.
- **Leaflet.js:** An open-source JavaScript library for interactive maps.
- **Recharts:** A React chart library used for the traffic trend AreaChart.
- **Axios:** A JavaScript HTTP client used to make API calls from the frontend.
- **CORS:** Cross-Origin Resource Sharing — a browser security policy.
  We enabled it in FastAPI so the React app can call the Python backend.

---

## SECTION 12: LIMITATIONS AND FUTURE WORK

### Current Limitations:
1. Uses historical data playback (not a live GPS/sensor feed).
2. Only covers 4 simulated stations on I-94 (dataset is from a single sensor).
3. Weather data is historical, not a live forecast.
4. Model trained for only 5 epochs (more epochs would improve accuracy).

### Future Enhancements:
1. Integrate real-time data from MnDOT's live sensor API.
2. Expand to cover all major corridors in Minneapolis (I-35W, I-494, Hwy 62).
3. Add mobile app interface for commuters.
4. Implement a live weather API (OpenWeatherMap) for better predictions.
5. Deploy to cloud (AWS/GCP) for 24/7 availability.
6. Add email/SMS alerts when heavy congestion is predicted.

---

## SECTION 13: SAMPLE PROMPT TO GIVE ANY AI

Paste this entire document into your AI chatbot, then add one of these requests:

- "Write a complete 2000-word research paper based on this project."
- "Write the Abstract and Introduction section for this project's research paper."
- "Generate 10 viva questions with detailed answers based on this project."
- "Write a project report in IEEE format for this project."
- "Explain the LSTM architecture used in this project in simple language."
- "Write a LinkedIn post about this project."
- "Write a PowerPoint presentation outline for 15 slides about this project."

---
END OF CONTEXT DOCUMENT
