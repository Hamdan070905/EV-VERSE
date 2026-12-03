# EVVERSE: INSTALLATION, CONFIGURATION & USER GUIDE
## Complete Setup Guide for Windows 10/11 Workstations

---

## 1. System Prerequisites

Before installing EVVERSE, ensure the host machine satisfies the following minimum requirements:
- **Operating System:** Windows 10 / Windows 11 (64-bit)
- **Processor:** Intel Core i5 (8th Gen+) / AMD Ryzen 5 or higher
- **RAM:** 8 GB minimum (16 GB recommended for 3D digital twin rendering)
- **Software Dependencies:**
  - **Python:** 3.11.x (verified on Python 3.11.9)
  - **Node.js:** v20.x or higher (verified on Node.js v24.15.0)
  - **npm:** v10.x or higher
  - **Web Browser:** Google Chrome, Microsoft Edge, or Firefox with WebGL 2.0 support

---

## 2. Environment Setup & Installation Steps

### Step 1: Open Windows PowerShell as Administrator
Navigate to the project root directory:
```powershell
cd D:\EVVERSE
```

### Step 2: Backend Python Virtual Environment Setup
Ensure Python 3.11 is installed, then create and activate the virtual environment:
```powershell
cd D:\EVVERSE\backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install backend dependencies:
```powershell
pip install --upgrade pip
pip install -r requirements.txt
```
*Key installed packages: `fastapi`, `uvicorn`, `sqlalchemy`, `pydantic`, `xgboost`, `scikit-learn`, `reportlab`, `pytest`.*

### Step 3: Database & Models Verification
Initialize the SQLite persistence schema and verify model availability:
```powershell
$env:PYTHONPATH='D:\EVVERSE\backend'
python -c "from database import init_db; init_db()"
```
*This initializes `D:\EVVERSE\backend\data\evverse.db` with all tables and active foreign-key constraints.*

Verify that the pre-trained machine learning models exist under `D:\EVVERSE\models`:
- `energy_predictor.pkl`
- `range_predictor.pkl`
- `anomaly_detector.pkl`

### Step 4: Frontend Installation
Open a second PowerShell terminal and install frontend packages:
```powershell
cd D:\EVVERSE\frontend
npm install
```

---

## 3. Launching the Application

### Starting the FastAPI Backend Daemon
From `D:\EVVERSE\backend`:
```powershell
$env:PYTHONPATH='D:\EVVERSE\backend'
.\.venv\Scripts\python.exe -m uvicorn api.main:app --app-dir D:\EVVERSE\backend --host 127.0.0.1 --port 8000
```
- **Backend Service URL:** `http://127.0.0.1:8000`
- **Interactive OpenAPI Documentation:** `http://127.0.0.1:8000/docs`
- **Real-Time WebSocket Feed:** `ws://127.0.0.1:8000/ws`

### Starting the React / Vite Frontend
From `D:\EVVERSE\frontend`:
```powershell
npm run dev
```
- **Cockpit Dashboard URL:** `http://localhost:5173`

---

## 4. User Guide: Operating the Cockpit

EVVERSE is organized into **eight dedicated engineering sections** accessible via the primary navigation bar:

1. **Overview:**
   - Click **Start Run** in the top action cluster to initiate vehicle simulation.
   - Adjust the **Throttle**, **Braking Force**, and **Road Gradient** sliders to evaluate dynamic kinematics.
   - Monitor live vehicle speed, state of charge, predicted range, and velocity sparkline.
   - Click **Stop** to finalize and persist the run to SQLite.
2. **Digital Twin:**
   - View the 580px high-resolution 3D vehicle canvas.
   - **Controls:** Left-click + drag to orbit camera; scroll wheel to zoom in/out.
   - Observe live dynamic tire rotation, suspension vibration, and real-time brake light illumination.
3. **Battery & Powertrain:**
   - Inspect the DC bus power flow diagram.
   - Observe the strict physical distinction between motor shaft power ($P_{\text{mech}} \le 150.0\text{ kW}$) and battery electrical draw ($P_{\text{elec}} \le 161.3\text{ kW}$).
   - Review terminal regenerative energy delivered vs stored chemical energy.
4. **AI Intelligence:**
   - Review the live XGBoost inference feature vector.
   - Check the Random Forest supervised anomaly classifier confidence score and active fault tree.
5. **Performance Optimizer:**
   - Toggle between **Driving Scenario Profiles** (`CITY`, `HIGHWAY`, `UPHILL`, `DOWNHILL`).
   - Compare energy consumption across `ECO`, `NORMAL`, and `SPORT` modes.
   - Observe automatic safety restrictions when battery SoC $< 20\%$ or thermal limits are approached.
6. **Simulation History:**
   - Browse persistent sessions stored in `evverse.db`.
   - Inspect discrete telemetry samples, predictions, optimizer evaluations, and fault events.
7. **Advanced Analytics:**
   - Analyze fleet-wide weighted efficiency and thermodynamic gradient curves.
   - Select multiple sessions in the comparison matrix to evaluate cross-session differentials.
8. **Engineering Reports:**
   - Select any recorded session and click **Download PDF**.
   - Generates an official, publication-quality vector PDF report detailing energy balances and Ground Truth residuals.

---

## 5. Troubleshooting Common Issues

| Issue / Error | Probable Root Cause | Resolution |
| :--- | :--- | :--- |
| `no such table: simulation_sessions` | SQLite database file was missing or not initialized | Run `$env:PYTHONPATH='D:\EVVERSE\backend'; python -c "from database import init_db; init_db()"` |
| `ModuleNotFoundError: No module named 'database'` | `PYTHONPATH` not pointing to backend folder | Ensure `$env:PYTHONPATH='D:\EVVERSE\backend'` is set before invoking python or pytest |
| `API Offline` badge in cockpit | FastAPI backend is not running on port 8000 | Verify Uvicorn is active on `http://127.0.0.1:8000` |
| 3D vehicle canvas is blank / black | WebGL hardware acceleration disabled in browser | Enable hardware acceleration in browser settings (`chrome://settings/system`) |
