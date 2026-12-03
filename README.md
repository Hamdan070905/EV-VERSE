# EVVERSE
## AI-Powered Electric Vehicle Digital Twin & Intelligent Performance Simulation System

[![Build Status](https://img.shields.io/badge/Build-Production%20Passing-brightgreen.svg)]()
[![Tests](https://img.shields.io/badge/Tests-23%2F23%20Passing-brightgreen.svg)]()
[![Python](https://img.shields.io/badge/Python-3.11.9-blue.svg)]()
[![React](https://img.shields.io/badge/React-19.3.1-61dafb.svg)]()
[![Vite](https://img.shields.io/badge/Vite-8.3.6-646cff.svg)]()
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688.svg)]()

EVVERSE is an end-to-end, cyber-physical Electric Vehicle Digital Twin and simulation platform. It bridges first-principles longitudinal physics modeling, battery equivalent circuit electrochemistry ($75\text{ kWh}$ NMC pack), and permanent magnet synchronous motor dynamics with gradient-boosted machine learning regressors (XGBoost) and a supervised Random Forest anomaly detector.

---

## Cockpit Interface & Digital Twin Visualizations

The EVVERSE interface is built on React 19 and Three.js/Fiber with an 8-stage automotive navigation cockpit:

### 1. Main Executive Cockpit & 3D Vehicle Stage
![Main Dashboard and 3D Vehicle](screenshots/01_main_dashboard_3d_vehicle.png)

### 2. AI Intelligence & Supervised Diagnostics
![AI Intelligence and Diagnostics](screenshots/02_ai_prediction_diagnostics.png)

### 3. Intelligent Driving Strategy Optimizer
![Intelligent Performance Optimizer](screenshots/03_intelligent_optimizer.png)

### 4. Persistent Simulation History (SQLite)
![Simulation History Browser](screenshots/04_simulation_history.png)

### 5. Advanced Fleet Analytics & Thermodynamic Curves
![Analytics Studio](screenshots/05_analytics_dashboard.png)

### 6. Multi-Session Comparative Differential Matrix
![Session Comparison Matrix](screenshots/06_session_comparison.png)

### 7. Official ISO 26262/WLTP PDF Report Export
![Automated PDF Engineering Report](screenshots/07_pdf_engineering_report.png)

---

## Core Feature Overview

- **Longitudinal Physics Simulation Engine (10 Hz):**
  - Aerodynamic drag ($C_d = 0.28, A_f = 2.2\text{ m}^2$), rolling resistance, and road gradient forces.
  - Traction motor mechanical power strictly capped at $150.0\text{ kW}$ ($350\text{ N}\cdot\text{m}$ max torque).
  - Battery DC electrical power calculated via inverter efficiency: $P_{\text{elec}} = \frac{150.0}{0.93} = 161.29\text{ kW}$.
  - Coulomb counting SoC integration and Ampere-hour throughput SOH degradation physics model.
  - Terminal regenerative energy vs stored chemical energy balance verified ($\eta_{\text{charge}} = 96.7\%$).
- **Dual-Pipeline Machine Learning:**
  - **XGBoost Energy Regressor:** Predicts dynamic trip consumption ($R^2 = 0.999$, $\text{MAE} = 0.732\text{ kWh/100km}$).
  - **XGBoost Range Regressor:** Predicts drivable range ($R^2 = 0.951$, $\text{MAE} = 20.19\text{ km}$).
  - **Random Forest Anomaly Classifier:** Supervised detection of electrical and thermal anomalies ($100\%$ precision/recall on synthetic validation).
- **Intelligent Driving Strategy Optimizer:**
  - Dynamic comparison of `ECO`, `NORMAL`, and `SPORT` driving profiles across terrain gradients.
  - Automatic safety overrides for low SoC ($< 20\%$) and elevated battery temperatures ($> 55^\circ\text{C}$).
- **Persistent Relational Database (SQLite + SQLAlchemy):**
  - Complete session persistence (`backend/data/evverse.db`) with foreign-key cascade enforcement.
  - Monotonic cumulative energy odometers preventing interval sampling loss.
- **Interactive 3D WebGL Digital Twin:**
  - Speed-synchronized tire angular velocity ($\omega = v / r$), pitch suspension damping, and dynamic red LED brake lighting.
- **Automated Report Generation:**
  - Publication-grade vector PDF compilation via ReportLab with kinematic curves and Ground Truth residuals.

---

## Technology Stack

| Layer | Technologies |
| :--- | :--- |
| **Backend & Physics** | Python 3.11.9, FastAPI, Uvicorn, NumPy, SciPy |
| **Machine Learning** | XGBoost, Scikit-Learn, Joblib, Pandas |
| **Persistence & PDF** | SQLite 3, SQLAlchemy 2.0, ReportLab Flowables |
| **Frontend Framework** | React 19.3.1, Vite 8.3.6 (Rolldown engine), JavaScript (ES2022) |
| **3D & Graphics** | Three.js (r187), React Three Fiber (v9.8), React Three Drei (v10.7) |
| **Charts & Icons** | Recharts 3.10.1, Lucide React 1.70, Inline SVG Kinematics |
| **Testing & QA** | Pytest 9.2, AnyIO, Headless Chrome WebGL |

---

## Installation & Quick Start

### 1. Prerequisites
- Windows 10/11 (64-bit)
- Python 3.11.x
- Node.js v20+ and npm

### 2. Backend Setup
```powershell
cd D:\EVVERSE\backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Initialize SQLite database
$env:PYTHONPATH='D:\EVVERSE\backend'
python -c "from database import init_db; init_db()"

# Start FastAPI backend server
python -m uvicorn api.main:app --app-dir D:\EVVERSE\backend --host 127.0.0.1 --port 8000
```
- API Documentation: `http://127.0.0.1:8000/docs`
- WebSocket Endpoint: `ws://127.0.0.1:8000/ws`

### 3. Frontend Setup
```powershell
cd D:\EVVERSE\frontend
npm install
npm run dev
```
- Cockpit Interface: `http://localhost:5173`

---

## Testing & Verification

Run the full backend test suite (all 23 tests):
```powershell
$env:PYTHONPATH='D:\EVVERSE\backend'
& D:\EVVERSE\backend\.venv\Scripts\pytest.exe D:\EVVERSE\backend\tests -v
```

Execute frontend production build:
```powershell
cd D:\EVVERSE\frontend
npm run build
```

---

## Technical Documentation Inventory

Comprehensive documentation is available in the [`docs/`](docs/) directory:
- [`docs/EVVERSE_Final_Project_Report.md`](docs/EVVERSE_Final_Project_Report.md): Complete B.Tech final-year technical report.
- [`docs/System_Architecture.md`](docs/System_Architecture.md): Multi-tier cyber-physical architecture and data flows.
- [`docs/Simulation_Workflow.md`](docs/Simulation_Workflow.md): Mathematical derivations for aerodynamics, battery ECM, and regeneration.
- [`docs/AI_Model_Architecture.md`](docs/AI_Model_Architecture.md): Machine learning pipelines, hyperparameters, and saved metrics.
- [`docs/Database_Design.md`](docs/Database_Design.md): Relational schema, ER diagram, foreign-key cascade rules, and indexing.
- [`docs/API_Documentation.md`](docs/API_Documentation.md): REST endpoints and 10 Hz WebSocket streaming protocol.
- [`docs/Installation_and_User_Guide.md`](docs/Installation_and_User_Guide.md): Complete Windows installation, execution, and user guide.
- [`docs/Testing_and_Evaluation.md`](docs/Testing_and_Evaluation.md): Test suite execution logs, physics validation, and bundle performance.

---

## Academic Disclaimer & Known Limitations

1. **Synthetic Data Disclosure:** The machine learning models were trained on synthetically generated drive-cycle datasets based on Newtonian differential equations rather than real-world physical vehicle CAN-bus fleet logging.
2. **Longitudinal Dynamics Boundary:** The physical model simulates longitudinal motion; lateral tire slip and active torque vectoring are not modeled.
3. **Lumped Thermal Approximation:** Cell temperatures are modeled using lumped-parameter convective equations rather than spatial 3D finite-element thermal analysis.
