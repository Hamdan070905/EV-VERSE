# EVVERSE: SYSTEM ARCHITECTURE SPECIFICATION
## AI-Powered Electric Vehicle Digital Twin & Intelligent Performance Simulation System

**Document Version:** 1.0.0  
**Target Platform:** Windows 10/11 Workstation / Edge Computing Unit  
**Classification:** Technical Architecture Specification  

---

## 1. High-Level Architectural Overview

EVVERSE is structured as a decoupled, multi-tier cyber-physical digital twin architecture comprising three principal layers:
1. **Cyber-Physical Simulation & Machine Learning Core (Backend):** Built on Python 3.11, integrating physics models, numerical integrators, supervised machine learning estimators (XGBoost, Random Forest), SQLite persistence through SQLAlchemy ORM, and high-throughput asynchronous communication (FastAPI, WebSocket, Uvicorn).
2. **Persistence & Historical Analytics Tier:** An embedded relational datastore (`evverse.db`) operating with foreign-key cascade enforcement, monotonic energy meters, batch telemetry ingestion, and automated ReportLab vector PDF compilation.
3. **Interactive 3D Digital Twin & Human-Machine Interface (Frontend):** A reactive single-page application built on React 19 and Vite 8, featuring Three.js/Fiber WebGL rendering, kinetic telemetry visualization, and an 8-stage automotive navigation system.

```mermaid
graph TB
    subgraph Client ["Client Presentation Tier (React 19 + Vite 8)"]
        UI["Automotive Cockpit UI (8 Navigation Sections)"]
        Canvas3D["Three.js / React Three Fiber (Digital Twin)"]
        Charts["Recharts + SVG Kinematics Engine"]
        WSClient["WebSocket Client (10 Hz Full-Duplex)"]
        RESTClient["Axios / Fetch REST Fallback Client"]
    end

    subgraph Server ["Application & Physics Gateway (FastAPI + Python 3.11)"]
        APIRouter["FastAPI REST Endpoints (/api/...)"]
        WSManager["WebSocket Connection Manager"]
        
        subgraph Engine ["Cyber-Physical Simulation Core (10 Hz)"]
            Physics["Longitudinal Vehicle Dynamics (Newtonian)"]
            Motor["PMSM Motor / Inverter Model (Cap: 150 kW)"]
            Battery["Electrochemical Battery ECM (75 kWh NMC)"]
            Thermal["Lumped Parameter Thermal Circuit (BMS)"]
            Degradation["Throughput Degradation Physics (SOH)"]
        end

        subgraph AI ["AI Intelligence & Optimization Engine"]
            XGBoostEnergy["XGBoost Energy Consumption Regressor"]
            XGBoostRange["XGBoost Driving Range Regressor"]
            RFAnomaly["Random Forest Supervised Anomaly Classifier"]
            SafetyGuards["Deterministic Threshold Rule Guards"]
            Optimizer["Performance Optimizer (ECO/NORMAL/SPORT)"]
        end

        subgraph AnalyticsPDF ["Analytics & Verification Engine"]
            AnalyticsService["Thermodynamic & Efficiency Analyzer"]
            ReportGen["ReportLab Automated PDF Report Generator"]
        end
    end

    subgraph Storage ["Persistence Tier (SQLite 3.x)"]
        ORM["SQLAlchemy ORM (Foreign Keys Enforced)"]
        DB[(evverse.db)]
    end

    UI --> WSClient
    UI --> RESTClient
    Canvas3D <--> UI
    Charts <--> UI

    WSClient <==> |ws://127.0.0.1:8000/ws| WSManager
    RESTClient --> |HTTP JSON| APIRouter

    WSManager --> Engine
    APIRouter --> Engine
    APIRouter --> AI
    APIRouter --> AnalyticsPDF

    Engine --> |10 Hz Physics State| AI
    Engine --> |10 Hz Broadcast| WSManager
    Engine --> |1 Hz Batched Telemetry| ORM

    AI --> |Inference Residuals & Faults| ORM
    AnalyticsPDF --> |Historical Aggregations| ORM
    AnalyticsPDF --> |Vector PDF Stream| APIRouter

    ORM --> DB
```

---

## 2. Core Subsystems and Layer Specifications

### 2.1 Physics Simulation Engine (`backend/simulation/`)
The physical simulation operates at a discrete step interval of $\Delta t = 0.1\text{ s}$ ($10\text{ Hz}$). The mathematical engine continuously calculates tractive resistance forces, motor shaft mechanical torque, terminal voltage and current, $I^2R$ internal cell resistive heating, and convective/conductive thermal transfers.

- **Kinematic Boundaries:**
  - Strict longitudinal dynamics (no lateral slip degrees of freedom modeled).
  - Maximum motor shaft power is strictly clamped:
    $$P_{\text{mech}} \le 150.0\text{ kW}$$
  - Inverter electrical conversion efficiency $\eta_{\text{motor}} = 0.93$. Consequently, peak battery electrical power draw is:
    $$P_{\text{elec}} = \frac{P_{\text{mech}}}{\eta_{\text{motor}}} = \frac{150,000}{0.93} = 161.29\text{ kW}$$
- **Energy Accounting:**
  - The simulation maintains monotonic cumulative meters:
    $$E_{\text{consumed}} = \int \max(0, P_{\text{elec}}) \, dt$$
    $$E_{\text{regenerated}} = \int \max(0, -P_{\text{elec}}) \, dt$$
  - Chemical energy stored inside the battery pack differs slightly from terminal electrical energy delivered due to Joule heating:
    $$\Delta E_{\text{chem}} = E_{\text{terminal}} - \int I^2 R_{\text{int}} \, dt$$

### 2.2 Artificial Intelligence & Diagnostics Subsystem (`backend/ai/`, `backend/diagnostics/`)
- **Trained Estimator Models:**
  - `models/energy_predictor.pkl`: Gradient-boosted regressor (XGBoost) trained on drive-cycle states predicting instantaneous energy consumption ($R^2 = 0.999$, $\text{MAE} = 0.732\text{ kWh/100km}$).
  - `models/range_predictor.pkl`: Gradient-boosted regressor (XGBoost) predicting remaining drivable range ($R^2 = 0.951$, $\text{MAE} = 20.19\text{ km}$).
  - `models/anomaly_detector.pkl`: Supervised Random Forest binary classifier trained on high-voltage electrical, thermal, and current anomalies ($100\%$ precision/recall on synthetic validation vectors).
- **Advisory Driving Strategy Optimizer (`backend/ai/optimizer.py`):**
  - Compares three distinct driving operational profiles (`ECO`, `NORMAL`, `SPORT`) against active road slope and battery SoC.
  - Automatically imposes safety overrides restricting `SPORT` mode if battery SoC $< 20\%$, temperature $> 55^\circ\text{C}$, or active diagnostic faults exist.

### 2.3 Persistence & Analytics Subsystem (`backend/database/`, `backend/analytics/`)
- Relational schema implemented via SQLAlchemy 2.0 with SQLite database file at `backend/data/evverse.db`.
- SQLite connection explicitly enables `PRAGMA foreign_keys=ON` via engine connect events.
- Automated cascading deletes guarantee that terminating or purging a session removes all child telemetry records, predictions, optimizer evaluations, and diagnostic events.
- Dedicated vector PDF compiler (`backend/analytics/report_generator.py`) builds ISO 26262/WLTP audit documents using ReportLab Flowables.

---

## 3. Communication Protocols and Data Flow

### 3.1 WebSocket Telemetry Stream (10 Hz Full-Duplex)
- **Endpoint:** `ws://127.0.0.1:8000/ws`
- **Protocol:** JSON message frames over WebSocket (RFC 6455).
- **Heartbeat & Fallback:** Client monitors socket health with automatic reconnection backoff ($2000\text{ ms}$). If disconnected, client falls back to polling `GET /api/simulation/status` at $1\text{ Hz}$.

### 3.2 REST API Interface
- Fully documented OpenAPI 3.0 interface hosted at `/docs`.
- Segregated route domains:
  - `/api/simulation/*`: Lifecycle control (start, stop, reset, controls update).
  - `/api/ai/*`: Single-shot ML prediction and multi-mode strategy optimization.
  - `/api/diagnostics/*`: Fault injection and anomaly inspection.
  - `/api/history/*`: SQLite session archive pagination and detail retrieval.
  - `/api/analytics/*`: Multi-session differentials, energy trends, and PDF exports.
