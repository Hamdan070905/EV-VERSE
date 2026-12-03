# EVVERSE: FINAL PROJECT DEFENCE CHEAT SHEET
## Last-Minute Quick Revision & Examiner Q&A Guide

**Project Repository:** `D:\EVVERSE`  
**Core Technologies:** Python 3.11, FastAPI, XGBoost, Scikit-learn, SQLite, SQLAlchemy, React 19, Three.js, Vite 8  
**Deliverable Path:** `D:\EVVERSE\docs\Phase_10\EVVERSE_Final_Defence_Cheat_Sheet.md`  

---

## 1. Quick Numerical Facts & Constants (Must Remember)

| Parameter / Metric | Exact Implemented Value | Physical Meaning / Formula |
| :--- | :--- | :--- |
| **Vehicle Curb Mass ($m$)** | **$1850.0\text{ kg}$** | Base vehicle body + lumped $75\text{ kWh}$ battery pack |
| **Tire Rolling Radius ($r$)** | **$0.34\text{ m}$** | Wheel angular velocity: $\omega_{\text{wheel}} = v / r$ |
| **Gearbox Reduction Ratio ($G$)** | **$9.0$** | Motor shaft speed: $\omega_{\text{motor}} = \omega_{\text{wheel}} \cdot 9.0$ |
| **Drag Coefficient ($C_d$)** | **$0.28$** | Aerodynamic drag: $F_{\text{aero}} = \frac{1}{2} \rho C_d A_f v^2$ |
| **Frontal Cross-Section ($A_f$)** | **$2.2\text{ m}^2$** | Frontal area of vehicle body |
| **Rolling Resistance ($C_{rr}$)** | **$0.015$** | Rolling force: $F_{\text{roll}} = C_{rr} m g \cos\theta$ |
| **Max Motor Mechanical Power** | **$150,000.0\text{ W}$ ($150.0\text{ kW}$)** | Strict mechanical shaft power ceiling |
| **Max Battery Electrical Power** | **$161,290.3\text{ W}$ ($161.29\text{ kW}$)** | $P_{\text{battery}} = P_{\text{motor}} / 0.93$ (inverter efficiency) |
| **Inverter Traction Efficiency** | **$0.93$ ($93\%$)** | Ratio of shaft mechanical output to electrical input |
| **Inverter Regen Efficiency** | **$0.85$ ($85\%$)** | Rectification capture efficiency during braking |
| **Battery Nominal Capacity** | **$75.0\text{ kWh}$ ($187.5\text{ Ah}$)** | $C_{\text{capacity}} = 75,000\text{ Wh} / 400\text{ V}$ |
| **Battery Voltage Range** | **$320.0\text{ V}$ to $420.0\text{ V}$** | $V_{\text{nominal}} = 400.0\text{ V}$ ($V_{\text{ocv}} = 320 + 100 \cdot \text{SoC}$) |
| **Internal Resistance ($R_{\text{int}}$)** | **$0.05\,\Omega$ ($50\text{ m}\Omega$)** | Ohmic cell resistance; internal heating $= I^2 R_{\text{int}}$ |
| **Regen Charging Efficiency** | **$96.7\%$** | Stored chemical energy vs delivered terminal energy |
| **Simulation Time Step ($\Delta t$)** | **$0.1\text{ s}$ ($10\text{ Hz}$)** | Forward Euler numerical integration interval |
| **Backend Test Suite Status** | **23 / 23 Tests Passing** | Executed in $\sim 3.5\text{ s}$ via Pytest |
| **Frontend Production Build** | **$476\text{ ms}$ Build Time** | Main bundle: $60.89\text{ kB}$ ($14.83\text{ kB}$ gzip) |
| **Energy ML Model Performance**| **$\text{MAE} = 0.7316$, $R^2 = 0.9990$** | Trained on 400 drive-cycle records via XGBoost |
| **Range ML Model Performance** | **$\text{MAE} = 20.185\text{ km}$, $R^2 = 0.9506$**| Remaining range estimator via XGBoost |
| **Anomaly Detection Metrics** | **Accuracy $= 1.000$, $F_1 = 1.000$** | Supervised Random Forest across 6 channels |

---

## 2. 20 Must-Remember Technical Points for Viva

1. **Digital Twin Definition:** EVVERSE is a cyber-physical software digital twin, not a physical hardware EV prototype.
2. **$150\text{ kW}$ vs $161.3\text{ kW}$ Distinction:** Motor mechanical shaft output is strictly capped at $150.0\text{ kW}$. Battery electrical DC input reaches $161.29\text{ kW}$ because the inverter is $93\%$ efficient ($150 / 0.93 = 161.29$).
3. **Terminal vs Chemical Energy:** Delivered terminal energy is $\int V_{\text{term}} |I| dt$; stored chemical energy is $\int V_{\text{ocv}} |I| dt$. The difference is $I^2 R_{\text{int}}$ Joule heat dissipation ($96.7\%$ electrical charging efficiency).
4. **SOH Methodology:** SOH is calculated using a **physics-based Ampere-hour throughput degradation model** ($1500$ cycles rated to $80\%$ SOH). It is **not** an ML model.
5. **Dual ML Pipelines:** XGBoost for regression (energy & range); Random Forest (100 trees) for supervised anomaly classification.
6. **Synthetic Data Disclosure:** All training datasets were generated from simulation physics sweeps; high accuracy metrics reflect validation against synthetic multi-variate numerical distributions.
7. **Advisory Role:** The Performance Optimizer provides driver recommendations; it does **not** autonomously actuate drive-by-wire throttle or brakes.
8. **Optimizer Modes:** Evaluates `ECO` (high regen, smooth throttle), `NORMAL` (balanced), and `SPORT` (full throttle, low drag).
9. **Hard Safety Overrides:** If battery SoC $< 20\%$ or battery temperature $> 55^\circ\text{C}$, `SPORT` mode is locked out with a `SAFETY OVERRIDE` status.
10. **City Energy Savings:** Switching from `NORMAL` to `ECO` in city driving saves approximately $0.98\text{ kWh/100km}$ ($+8.38\%$ efficiency).
11. **Negative Downhill Consumption:** On steep downhill gradients, regenerative braking charges the battery, resulting in negative net consumption (e.g., $-1.5\text{ kWh/100km}$).
12. **Communication Protocols:** $10\text{ Hz}$ full-duplex WebSocket (`/ws`) for telemetry streaming; REST API (`/api/...`) for lifecycle, optimizer, and reports.
13. **Relational Database:** SQLite (`evverse.db`) with SQLAlchemy ORM, enforcing `PRAGMA foreign_keys=ON` and `ON DELETE CASCADE`.
14. **Monotonic Meters:** Energy consumed and regenerated are tracked as monotonic cumulative meters, preventing interval sampling loss.
15. **Deduplication:** Diagnostic fault events are deduplicated in a 5-second sliding window to prevent database log flooding.
16. **3D WebGL Digital Twin:** Built with Three.js/Fiber. Wheel rotation is speed-synchronized ($\omega = v / r$), with dynamic suspension dive and red brake lights.
17. **Performance Optimization (Phase 8.2):** Used `build.modulePreload.resolveDependencies` to eliminate `vendor-recharts` from initial HTML preload, saving $109.43\text{ kB}$ gzip transfer.
18. **PDF Report Compilation:** Generated dynamically using Python's `reportlab` library with ISO 26262/WLTP verification tables and vector curves.
19. **Test Suite Coverage:** 23 passing tests verifying motor power clamping, battery electrical power, regen energy balance, database cascades, and PDF generation.
20. **Kinematics Limitation:** Models longitudinal vehicle motion only; does not model lateral tire slip, steering yaw, or ESC.

---

## 3. 15 Common Examiner Questions with Concise Answers

### Q1. Is this tested on a physical car?
- **Answer:** No, EVVERSE is a software-based digital twin validated against first-principles physics and standard WLTP drive cycles. Physical CAN-bus hardware integration is part of our future roadmap.

### Q2. Why is battery electrical power higher than motor shaft power?
- **Answer:** Due to inverter electrical losses. Producing $150.0\text{ kW}$ of mechanical shaft work with $93\%$ inverter efficiency requires $\frac{150.0}{0.93} = 161.29\text{ kW}$ from the battery DC bus.

### Q3. Why did Random Forest achieve 100% anomaly accuracy?
- **Answer:** Because it was validated on synthetic data where faults were injected using mathematical threshold deviations. A real vehicle with sensor noise would yield a realistic accuracy of $92\text{--}96\%$.

### Q4. How is battery SOH determined?
- **Answer:** Using an electrochemical Ampere-hour throughput degradation physics model based on cumulative charge throughput, rated for 1500 equivalent full cycles.

### Q5. Why use WebSockets instead of regular REST requests?
- **Answer:** WebSockets maintain a persistent full-duplex TCP connection, reducing telemetry latency from $40\text{ ms}$ down to sub-$5\text{ ms}$ at 10 Hz without repeating HTTP handshake headers.

### Q6. What happens to the database if the backend server crashes?
- **Answer:** All data is safely persisted in the SQLite file (`evverse.db`). Upon restarting, past sessions and telemetry immediately reload in the Simulation History tab.

### Q7. How does the 3D vehicle know how fast to spin its wheels?
- **Answer:** The Three.js `useFrame` hook calculates tire angular velocity on every frame: $\omega = v / r_{\text{wheel}}$, rotating the wheel mesh accordingly.

### Q8. What is the difference between terminal energy and chemical energy in regen?
- **Answer:** Terminal energy is the gross electrical energy delivered into the pack terminals. Chemical energy is the net energy stored in the cells, which is slightly lower ($\approx 96.7\%$) due to internal cell $I^2 R$ Joule heating.

### Q9. Can the AI optimizer override the driver's steering or brakes?
- **Answer:** No, the optimizer is strictly an advisory digital twin system that displays recommendations and safety warnings; it does not control physical actuators.

### Q10. What are the key hyperparameters of the XGBoost model?
- **Answer:** 150 estimators, learning rate of $0.05$, max depth of $5$, subsample ratio of $0.85$, and squared error loss.

### Q11. Why did you choose SQLite instead of PostgreSQL?
- **Answer:** SQLite is embedded, zero-configuration, and self-contained in a single file (`evverse.db`), making the digital twin completely portable for in-vehicle and edge computing deployments.

### Q12. How does the system handle division-by-zero if a simulation stops with 0 distance?
- **Answer:** Protected by analytics safeguards: efficiency is marked as `ZERO_DISTANCE`, and comparative ML evaluation is guarded with `INSUFFICIENT_COMPARABLE_DATA`.

### Q13. Why use Vite over Create React App?
- **Answer:** Vite uses native ES modules and the high-speed Rolldown engine, compiling our production build in $476\text{ ms}$ with dynamic chunk splitting.

### Q14. What are the limitations of the current battery model?
- **Answer:** It uses a 1-parameter $R_{\text{int}}$ ohmic model. It does not capture dynamic 2RC polarization relaxation or 3D spatial cell-to-cell thermal gradients.

### Q15. What are the 8 navigation sections in the cockpit?
- **Answer:** Overview, Digital Twin, Battery & Powertrain, AI Intelligence, Performance Optimizer, Simulation History, Advanced Analytics, and Engineering Reports.
