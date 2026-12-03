# EVVERSE: COMPLETE LIVE DEMONSTRATION GUIDE
## 7–10 Minute Academic Presentation & Evaluator Walkthrough

**Target Evaluation Time:** 7 to 10 Minutes  
**Document Version:** 1.0.0  
**Target Environment:** Windows 10/11 Workstation (Localhost)  
**Deliverable Path:** `D:\EVVERSE\docs\Phase_10\EVVERSE_Live_Demo_Guide.md`  

---

## 1. Pre-Demonstration Checklist (T-Minus 5 Minutes)

Complete these verification checks before the evaluation panel arrives:

1. **Terminal Environment Ready:** Open two separate Windows PowerShell windows.
2. **Ports Available:** Ensure ports `8000` (FastAPI backend) and `5173` (Vite frontend) are free.
3. **Database Verified:** Ensure `D:\EVVERSE\backend\data\evverse.db` exists.
4. **Browser Hardware Acceleration:** Ensure Google Chrome / Microsoft Edge has WebGL enabled (`chrome://settings/system` -> "Use graphics acceleration when available").
5. **Display Resolution:** Recommended display setting is **1920 × 1080** or **1440 × 900** at 100% zoom.
6. **Backend Pre-Flight Test:** Run `pytest backend/tests` to verify all 23 tests pass.

---

## 2. Starting the Backend & Frontend Services

### Step 1: Launch FastAPI Backend (Terminal 1)
```powershell
cd D:\EVVERSE\backend
$env:PYTHONPATH='D:\EVVERSE\backend'
.\.venv\Scripts\python.exe -m uvicorn api.main:app --app-dir D:\EVVERSE\backend --host 127.0.0.1 --port 8000
```
- **Expected Terminal Output:**
  ```
  INFO:     Started server process
  INFO:     Waiting for application startup.
  [EVVERSE AI] Machine learning models initialized successfully.
  [EVVERSE DB] Database schema verified at sqlite:///D:\EVVERSE\backend\data\evverse.db
  INFO:     Application startup complete.
  INFO:     Uvicorn running on http://127.0.0.1:8000
  ```
- **Quick Health Check:** In browser, navigate to `http://127.0.0.1:8000/api/health` -> should return `{"status": "healthy", "ai_available": true}`.

### Step 2: Launch React Cockpit (Terminal 2)
```powershell
cd D:\EVVERSE\frontend
npm run dev
```
- **Expected Terminal Output:**
  ```
  VITE v8.3.6  ready in 254 ms
  ➜  Local:   http://localhost:5173/
  ```

---

## 3. Step-by-Step 8-Minute Demonstration Script

| Timeline | Section Demonstrated | Evaluator Focus & Spoken Script |
| :--- | :--- | :--- |
| **0:00 – 1:00** | **System Overview & Initialization** | Introduce EVVERSE as a cyber-physical digital twin. Show real-time cluster badges: `API Online`, `DB: READY`, `AI: MODELS ACTIVE`. |
| **1:00 – 2:30** | **Kinematics & Interactive 3D Digital Twin** | Click **Start Run**. Adjust throttle to $60\%$. Point out tire rotation speed-sync, suspension heave, and pitch damping. |
| **2:30 – 3:45** | **Battery & Powertrain Architecture** | Explain physical power limit: motor mechanical power capped at $150.0\text{ kW}$ vs battery electrical input of $161.29\text{ kW}$ ($93\%$ efficiency). |
| **3:45 – 5:00** | **AI Intelligence & Anomaly Detection** | Show XGBoost live energy/range predictions. Demonstrate Random Forest fault detector with nominal status. |
| **5:00 – 6:15** | **Intelligent Performance Optimizer** | Toggle driving scenario profiles (CITY vs HIGHWAY). Show ECO recommendation with $+0.98\text{ kWh/100km}$ savings. |
| **6:15 – 7:15** | **History & SQLite Persistence** | Click **Stop**. Navigate to Simulation History. Show instant persistence of the run with discrete telemetry samples. |
| **7:15 – 8:30** | **Analytics & PDF Export** | Show cross-session comparison matrix. Click **Download PDF** to export official ISO 26262/WLTP verification report. |

---

## 4. Detailed Step-by-Step Actions & Expected Observations

### Demonstration Stage 1: Overview & Controls Dynamics
1. Navigate to `http://localhost:5173/`. The active tab is **Overview**.
2. Point out the top header:
   - Green pulsing dot: `API Online`
   - Cyan database icon: `DB: X SESSIONS`
   - Mint circuit icon: `AI: MODELS ACTIVE`
   - Right badge: `○ SIMULATION IDLE`
3. Click the green **Start Run** button in the action cluster.
   - **Expected Observation:** The status badge turns green (`● SIMULATION STREAMING`). The vehicle speed begins accelerating smoothly. Odometer numbers update at 10 Hz.
4. Drag the **Acceleration (Throttle)** slider from $50\%$ to $90\%$.
   - **Expected Observation:** Speed accelerates toward highway velocity ($100+\text{ km/h}$). The live velocity sparkline dynamically graphs the acceleration curve.
5. Drag the **Braking Force** slider to $60\%$.
   - **Expected Observation:** The 3D vehicle brake lights illuminate bright red. Deceleration increases. The battery current switches to negative (regenerative charging), and `REGENERATED` energy increases monotonically.
6. Drag the **Road Gradient (Slope)** slider to $+10\%$ ($+5.7^\circ$).
   - **Expected Observation:** The 3D vehicle pitches upward on the road grid. Predicted energy consumption climbs from $\sim 11.7$ to $24.5\text{ kWh/100km}$ due to gravitational resistance.

### Demonstration Stage 2: Fullscreen 3D Digital Twin
1. Click the **Digital Twin** tab on the navigation bar.
2. Left-click and drag across the canvas:
   - **Expected Observation:** The camera orbits 360° around the vehicle model.
3. Scroll mouse wheel:
   - **Expected Observation:** Smooth zoom into the wheel spokes and chassis underbody.
4. Explain the kinetic features to examiners:
   - *"The tire angular velocity is calculated continuously from road velocity ($\omega = v / r$)."*
   - *"The chassis responds to dynamic weight transfer: squatting on acceleration and diving under braking."*

### Demonstration Stage 3: Battery & Powertrain Architecture
1. Click the **Battery & Powertrain** tab.
2. Point to the **Power Flow Diagram**:
   - Show `BATTERY DC BUS` ($P_{\text{elec}}$) $\to$ `η = 93%` $\to$ `INVERTER / MOTOR` ($P_{\text{mech}}$).
   - Point to the row: `Motor Mechanical Output: Max 150.0 kW`.
   - Explain: *"Our physics engine enforces a strict physical clamp at 150.0 kW on the motor shaft. The DC bus draws 161.29 kW because 7% is dissipated as inverter electrical loss."*
3. Point to **Energy Accounting**:
   - Show `Terminal Regenerative Energy Delivered` vs `Stored Chemical Energy`.
   - Explain: *"Due to internal resistance $I^2R$ Joule heating, the chemical energy stored is approximately 96.7% of the terminal electrical power."*
4. Point to **Battery Health (SOH)**:
   - Show $100.0000\%$ with `PHYSICS` badge.
   - Explain: *"We do not invent an unproven ML model for cell aging; SOH is computed from continuous Ampere-hour throughput degradation physics."*

### Demonstration Stage 4: AI Intelligence & Supervised Diagnostics
1. Click the **AI Intelligence** tab.
2. Point to the 4 KPI cards:
   - `AI PREDICTED RANGE`: XGBoost prediction (e.g., $544.8\text{ km}$).
   - `AI PREDICTED CONSUMPTION`: XGBoost prediction (e.g., $11.70\text{ kWh/100km}$).
   - `ANOMALY PROBABILITY`: Random Forest output ($2.8\%$).
   - `AI SYSTEM STATUS`: `ALL POWERTRAIN METRICS NOMINAL` (Mint badge).
3. Review the **Inference Feature Vector** on the right side:
   - Walk examiners through the 7 real-time inputs feeding into XGBoost.

### Demonstration Stage 5: Intelligent Performance Optimizer
1. Click the **Performance Optimizer** tab.
2. Click the `CITY` driving profile and `NORMAL` current strategy buttons.
   - **Expected Observation:** The recommendation banner highlights `ECO` mode with $+0.98\text{ kWh/100km}$ potential savings and $+8.38\%$ efficiency delta.
3. Toggle between `ECO`, `NORMAL`, and `SPORT` alternatives cards.
4. Point out the **Safety Override Gate**:
   - Explain: *"If battery SoC drops below 20% or battery temperature exceeds 55°C, the optimizer automatically engages safety overrides, restricting SPORT mode."*

### Demonstration Stage 6: History & SQLite Relational Storage
1. Click the red **Stop** button in the header action cluster.
2. Click the **Simulation History** tab.
3. Point out the left sidebar:
   - The just-completed run appears as `Session #X` with exact duration, distance, driving profile, and status `STOPPED`.
4. Click on the session to open the **Inspector View**:
   - Point out the sub-tabs: `Telemetry Samples`, `AI Predictions`, `Optimizer History`, and `Diagnostic Events`.
   - Explain: *"All records are persisted in SQLite (evverse.db) with foreign-key cascades, surviving application restarts."*

### Demonstration Stage 7: Advanced Analytics & PDF Report Generation
1. Click the **Advanced Analytics** tab.
   - Point out that Vite dynamically imports `AnalyticsDashboard` and `recharts` only when this tab is selected, keeping initial page load fast.
2. Show the **Thermodynamic Time-Series Curves** (Speed vs SoC and Battery vs Motor Temperature).
3. Point to the **Session Comparison Matrix**: select two recorded sessions and click **Compare Selected Sessions**.
   - Show cross-session efficiency delta ($\Delta\text{kWh/100km}$) and thermal delta.
4. Click the **Engineering Reports** tab.
5. In the preview panel, click **Export Official PDF Report (Session #X)**.
   - **Expected Observation:** Browser downloads `EVVERSE_Engineering_Report_Session_X.pdf`.
   - Open the PDF and show the vector charts, energy tables, and ISO 26262 audit compliance formatting.

---

## 5. Common Errors & Immediate Recovery Instructions

| Scenario | Immediate Symptom | Fast Recovery Command |
| :--- | :--- | :--- |
| **Backend terminal crashed** | Topbar badge shows `API Offline` | Open Terminal 1: `$env:PYTHONPATH='D:\EVVERSE\backend'; .\backend\.venv\Scripts\python.exe -m uvicorn api.main:app --app-dir D:\EVVERSE\backend --port 8000` |
| **Vite port in use** | Vite starts on `localhost:5174` | Kill existing Node processes: `Get-Process node \| Stop-Process -Force`, then run `npm run dev` |
| **Database locked error** | SQLite report download pauses | Stop simulation before generating PDF reports to release transaction locks |
| **3D model not rotating** | Vehicle wheels stationary | Check vehicle road speed in Overview: if speed is $0.0\text{ km/h}$, increase Throttle slider |

---

## 6. Offline / Backup Demonstration Plan

If the live presentation projector cannot run WebGL or localhost fails:

1. **Backup Presentation Slides:** Open `docs/Phase_10/EVVERSE_Final_Presentation.pptx` (contains genuine screenshots of all 8 cockpit views).
2. **Pre-Generated PDF Audit Report:** Open `backend/data/session_1_verified.pdf` to demonstrate the ReportLab output.
3. **Automated Verification Proof:** Run the pytest command live to prove all 23 tests pass:
   ```powershell
   $env:PYTHONPATH='D:\EVVERSE\backend'; pytest backend/tests -v
   ```
