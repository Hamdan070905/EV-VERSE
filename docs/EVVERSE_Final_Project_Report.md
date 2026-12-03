# EVVERSE: COMPLETE TECHNICAL PROJECT REPORT
## AI-Powered Electric Vehicle Digital Twin & Intelligent Performance Simulation System

**Degree:** Bachelor of Technology (B.Tech) in Computer Science & Engineering / Automotive Electronics  
**Academic Year:** 2025–2026  
**Project Repository:** `D:\EVVERSE`  

---

## Abstract

Electric vehicle (EV) engineering requires precise multi-domain optimization bridging electrochemistry, thermodynamics, powertrain kinematics, and artificial intelligence. Traditional vehicle simulation platforms frequently suffer from fragmented tooling, high licensing costs, lack of interactive 3D telemetry visualization, and rigid black-box architectures. 

This project presents **EVVERSE**, an end-to-end, cyber-physical Electric Vehicle Digital Twin and Intelligent Performance Simulation Platform. EVVERSE integrates first-principles Newtonian physics, an equivalent circuit battery model ($75\text{ kWh}$ NMC pack), and permanent magnet synchronous motor dynamics with gradient-boosted machine learning regressors (XGBoost) and a supervised Random Forest anomaly detector. The platform features an asynchronous backend (FastAPI, Python 3.11, WebSocket at $10\text{ Hz}$, SQLite persistent session archiving with SQLAlchemy ORM), an automated ReportLab vector PDF report engine, and an interactive 3D WebGL vehicle digital twin (React 19, Three.js, Vite 8). 

Targeted verification tests demonstrate strict compliance with physical conservation laws: motor mechanical power is capped at $150.0\text{ kW}$ while battery electrical power reflects inverter efficiency ($161.29\text{ kW}$ max), and regenerative braking energy balances stored chemical energy within internal resistance Joule losses ($\eta_{\text{charge}} = 96.7\%$). The entire system passes 23 automated unit and integration tests, delivering a production-ready automotive research and educational tool.

---

## 1. Introduction & Problem Statement

### 1.1 Background
The global automotive paradigm has shifted rapidly toward electric mobility. Accelerating this transition demands software-in-the-loop (SIL) and model-in-the-loop (MIL) simulation environments capable of predicting energy consumption, battery degradation, thermal limits, and diagnostic anomalies under diverse operating cycles.

### 1.2 Problem Statement
Commercial automotive simulation suites (e.g., MATLAB/Simulink, IPG CarMaker, AVL CRUISE) provide extensive physics modeling but exhibit several core limitations for modern research and education:
1. **Monolithic & Proprietary Architectures:** High licensing expenses and closed ecosystems prevent rapid integration of modern web technologies and custom machine learning pipelines.
2. **Disjointed Telemetry & Machine Learning:** ML models are typically trained offline on isolated CSV exports rather than evaluated in real time in a closed-loop digital twin.
3. **Absence of Unified Real-Time Visualization:** Lack of browser-accessible, interactive 3D digital twin cockpits with simultaneous thermodynamic, kinematic, and diagnostic monitoring.
4. **Poor Historical Auditing:** Ad-hoc data recording without relational session persistence, multi-run comparison differentials, and automated PDF engineering certification.

---

## 2. Proposed System & Key Contributions

EVVERSE resolves these limitations by delivering a unified, open-source, cyber-physical platform with the following core contributions:

1. **First-Principles Longitudinal Physics Engine:** Models aerodynamic drag, rolling resistance, gravitational gradient forces, motor torque limits, and battery equivalent circuit thermodynamics at $10\text{ Hz}$.
2. **Dual-Pipeline Machine Learning Integration:**
   - **XGBoost Regressors:** Trained on drive cycles to predict real-time dynamic energy consumption ($R^2 = 0.999$, $\text{MAE} = 0.732\text{ kWh/100km}$) and remaining range ($R^2 = 0.951$, $\text{MAE} = 20.19\text{ km}$).
   - **Random Forest Anomaly Detector:** Supervised multi-channel classifier identifying high-voltage faults, overheating, and current spikes ($100\%$ precision/recall on synthetic validation).
3. **Intelligent Driving Strategy Optimizer:** Evaluates `ECO`, `NORMAL`, and `SPORT` driving profiles across varying road gradients and battery states, issuing advisory recommendations with hard safety overrides for low SoC and thermal stress.
4. **Persistent SQLite Architecture:** High-throughput session lifecycle management, storing discrete $10\text{ Hz}$ telemetry batches, prediction ground truths, and deduplicated diagnostic events with enforced foreign-key cascading.
5. **Interactive 3D WebGL Digital Twin:** Built with Three.js/Fiber, featuring speed-synchronized tire rotation, reactive pitch suspension damping, dynamic LED braking glow, and an 8-stage automotive navigation cockpit.
6. **Automated Engineering Report Generation:** Direct on-demand compilation of publication-quality ISO 26262/WLTP PDF audit reports via ReportLab.

---

## 3. Mathematical Modeling & Physics Equations

### 3.1 Longitudinal Road Resistance
The net tractive force required to propel the vehicle is:
$$F_{\text{net}} = F_{\text{tractive}} - (F_{\text{aero}} + F_{\text{roll}} + F_{\text{grade}})$$
Where:
- **Aerodynamic Drag:** $F_{\text{aero}} = \frac{1}{2} \cdot \rho_{\text{air}} \cdot C_d \cdot A_f \cdot v^2$ ($\rho = 1.225\text{ kg/m}^3, C_d = 0.28, A_f = 2.2\text{ m}^2$)
- **Rolling Resistance:** $F_{\text{roll}} = C_{rr} \cdot m \cdot g \cdot \cos(\theta)$ ($C_{rr} = 0.015, m = 1850\text{ kg}, g = 9.81\text{ m/s}^2$)
- **Gradient Force:** $F_{\text{grade}} = m \cdot g \cdot \sin(\theta)$

Vehicle acceleration is integrated using Forward Euler:
$$a(t) = \frac{F_{\text{net}}(t)}{m}, \quad v(t + \Delta t) = v(t) + a(t) \cdot \Delta t, \quad x(t + \Delta t) = x(t) + v(t) \cdot \Delta t$$

### 3.2 Drivetrain & Motor Constraints
- Wheel angular speed: $\omega_{\text{wheel}} = \frac{v}{r_{\text{wheel}}}$ ($r_{\text{wheel}} = 0.34\text{ m}$)
- Motor shaft speed: $\omega_{\text{motor}} = \omega_{\text{wheel}} \cdot G_{\text{ratio}}$ ($G_{\text{ratio}} = 9.0$)
- Motor mechanical power cap:
  $$P_{\text{mech}} = \min(T_{\text{motor}} \cdot \omega_{\text{motor}}, 150000.0\text{ W})$$

### 3.3 Battery Equivalent Circuit Model (ECM)
Battery terminal voltage incorporates open-circuit voltage and internal resistance:
$$V_{\text{ocv}}(\text{SoC}) = 320.0 + (420.0 - 320.0) \cdot \text{SoC}$$
$$V_{\text{term}} = V_{\text{ocv}} - I \cdot R_{\text{int}} \quad (R_{\text{int}} = 0.05\,\Omega)$$
Solving for battery DC terminal current:
$$I = \frac{V_{\text{ocv}} - \sqrt{V_{\text{ocv}}^2 - 4 \cdot R_{\text{int}} \cdot P_{\text{elec}}}}{2 \cdot R_{\text{int}}}$$
State of Charge update:
$$\text{SoC}(t + \Delta t) = \text{SoC}(t) - \frac{I \cdot \Delta t}{C_{\text{capacity, Ah}} \cdot 3600} \cdot 100\% \quad (C_{\text{capacity}} = 187.5\text{ Ah})$$

### 3.4 Power & Energy Boundary Distinction
$$\text{Propulsion: } P_{\text{battery}} = \frac{P_{\text{mech}}}{\eta_{\text{motor}}} = \frac{150.0\text{ kW}}{0.93} = \mathbf{161.29\text{ kW}}$$
$$\text{Regeneration: } P_{\text{battery}} = P_{\text{mech}} \cdot \eta_{\text{regen}} = P_{\text{mech}} \cdot 0.85$$
Chemical stored energy versus terminal electrical energy:
$$\Delta E_{\text{chem}} = E_{\text{terminal}} - \int I^2 R_{\text{int}} \, dt \implies \frac{\Delta E_{\text{chem}}}{E_{\text{terminal}}} \approx 96.7\%$$

---

## 4. Artificial Intelligence Architecture & Validation

```mermaid
graph LR
    subgraph Inputs ["Kinematic & Electrical Inputs"]
        X["v, a, slope, SoC, T_bat, T_motor, brake"]
        XDiag["T_bat, V, I, P_motor, SoC, P_bat"]
    end
    subgraph Models ["Supervised Models"]
        M1["XGBoost Energy Regressor"]
        M2["XGBoost Range Regressor"]
        M3["Random Forest Classifier"]
    end
    subgraph Predictions ["Predictions & Controls"]
        Y1["Predicted kWh/100km (MAE 0.73)"]
        Y2["Estimated Range km (MAE 20.18)"]
        Y3["Fault Tree / Anomaly Flag"]
    end
    X --> M1 --> Y1
    X --> M2 --> Y2
    XDiag --> M3 --> Y3
```

### Actual Saved Model Metrics:
- **Energy Regressor:** $R^2 = 0.9990$, $\text{MAE} = 0.7316\text{ kWh/100km}$, $\text{RMSE} = 1.0397\text{ kWh/100km}$ ($80$ test records).
- **Range Regressor:** $R^2 = 0.9506$, $\text{MAE} = 20.185\text{ km}$, $\text{RMSE} = 33.209\text{ km}$ ($61$ test records).
- **Anomaly Classifier:** Accuracy $= 1.000$, $F_1 = 1.000$, Precision $= 1.000$, Recall $= 1.000$ ($300$ validation vectors).

> **Synthetic Dataset Disclaimer:** All training datasets (`data/ev_dataset.csv`, `data/anomaly_dataset.csv`) were generated from deterministic mathematical simulation sweeps rather than real-world vehicle physical logging. High metric scores reflect validation against synthetic multi-variate numerical distributions.

---

## 5. Software & System Implementation

### 5.1 Frontend Cockpit Navigation (React 19 + Vite 8)
Organized into 8 dedicated engineering modules:
1. **Overview:** Executive KPIs, live 3D preview, driving sliders, velocity sparkline.
2. **Digital Twin:** Full 580px Three.js canvas with interactive orbit camera, suspension heave, and tire rotation.
3. **Battery & Powertrain:** DC power flow diagrams, inverter loss metrics, terminal vs chemical energy, thermal progress bars.
4. **AI Intelligence:** Feature vector telemetry, XGBoost forecasts, Random Forest fault hierarchy.
5. **Performance Optimizer:** Advisory strategy evaluator (ECO, NORMAL, SPORT) with low-SoC/thermal safety overrides.
6. **Simulation History:** SQLite session browser with sub-tabs for telemetry samples, predictions, optimizer runs, and faults.
7. **Advanced Analytics:** Thermodynamic time-series charts, fleet efficiency KPIs, cross-session comparison matrix.
8. **Engineering Reports:** Direct vector PDF generation and document preview.

### 5.2 Performance & Bundle Optimization
- Vite's official `build.modulePreload.resolveDependencies` filters `vendor-recharts` out of the initial HTML head, saving $109.43\text{ kB}$ gzip transfer on initial load.
- Main entry bundle size: **$60.89\text{ kB}$** ($14.83\text{ kB}$ gzip).
- Total build time: **$541\text{ ms}$** via Rolldown engine.

---

## 6. Testing, Verification & Results

The system undergoes continuous automated testing via pytest:
```
============================= 23 passed in 3.72s =============================
```
- **Physics Boundary Tests:** Motor shaft power clamped to $150.0\text{ kW}$; battery electrical power reaches $161.29\text{ kW}$; regenerative chemical energy balances within $96.7\%$ of terminal energy.
- **Relational Integrity Tests:** Foreign-key deletion cascading verified on SQLite schema.
- **Analytics Safeguards:** Protected against division-by-zero on $0\text{ km}$ stationary runs.

---

## 7. Limitations & Future Work

1. **Longitudinal Dynamics Only:** Current kinematics do not model lateral tire slip, electronic stability control (ESC), or yaw torque vectoring.
2. **Lumped Thermal Model:** Assumes uniform cell pack temperature rather than 3D spatial cell-to-cell thermal gradients.
3. **Synthetic Training Data:** Future iterations should train models on hardware-in-the-loop (HIL) testbench or physical OBD-II / CAN-bus fleet logs.
4. **Electrochemical Diffusion:** Battery equivalent circuit model uses an $R_{\text{int}}$ ohmic approximation; future work can integrate dual-polarization RC networks ($2\text{RC ECM}$).

---

## 8. Conclusion

EVVERSE establishes a cohesive, high-performance Electric Vehicle Digital Twin and simulation platform. By unifying physics-based vehicle dynamics, supervised machine learning estimators, persistent relational history, automated compliance PDF reporting, and an interactive 3D WebGL cockpit, EVVERSE provides a comprehensive reference implementation for academic research and advanced engineering education.

---

## References

1. G. Pistoia, *Electric and Hybrid Vehicles: Power Sources, Models, Sustainability, Infrastructure and the Market*. Elsevier, 2010.
2. J. Larminie and J. Lowry, *Electric Vehicle Technology Explained*. John Wiley & Sons, 2012.
3. T. Chen and C. Guestrin, "XGBoost: A Scalable Tree Boosting System," in *Proc. ACM SIGKDD Int. Conf. Knowl. Discov. Data Min.*, 2016, pp. 785–794.
4. L. Breiman, "Random Forests," *Machine Learning*, vol. 45, no. 1, pp. 5–32, 2001.
5. ISO 26262-1:2018, *Road vehicles — Functional safety*. International Organization for Standardization, Geneva, Switzerland.
6. United Nations ECE, *Addendum 153: UN Regulation No. 154 — Uniform provisions concerning the approval of light duty passenger and commercial vehicles with regards to criteria emissions, CO2 emissions and fuel consumption (WLTP)*, 2021.
