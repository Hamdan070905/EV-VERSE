# EVVERSE: AI MODEL ARCHITECTURE & INFERENCE SPECIFICATION

---

## 1. Machine Learning Pipeline Overview

EVVERSE deploys two distinct machine learning pipelines:
1. **Energy & Driving Range Regressors:** Supervised Gradient Boosted Decision Trees (XGBoost) trained on drive-cycle kinematic features to predict dynamic trip energy consumption ($\text{kWh/100km}$) and remaining drivable range ($\text{km}$).
2. **Supervised Anomaly & Fault Classifier:** Random Forest ensemble classifier trained on multi-channel electrical, thermal, and kinematic features to detect cell overvoltage, thermal runaway, motor overheating, and sensor anomalies.

```mermaid
graph TD
    subgraph LiveTelemetry ["Live Telemetry Feature Stream"]
        Speed["Speed (km/h)"]
        Accel["Acceleration (m/s^2)"]
        Slope["Road Gradient (rad)"]
        SOC["Battery SoC (%)"]
        BT["Battery Temp (°C)"]
        MT["Motor Temp (°C)"]
        Volt["Terminal Voltage (V)"]
        Curr["Pack Current (A)"]
        Power["Motor Power (kW)"]
    end

    subgraph FeatureEngineering ["Feature Extraction & Scaling"]
        Vector["7-Feature Kinematic Vector (XGBoost)"]
        DiagVector["6-Feature Electrical/Thermal Vector (RF)"]
    end

    subgraph Estimators ["Machine Learning Estimators"]
        XGBEnergy["XGBoost Regressor: Energy Consumption"]
        XGBRange["XGBoost Regressor: Range Estimation"]
        RFModel["Random Forest: Anomaly Classifier (100 Trees)"]
    end

    subgraph Outputs ["Inference & Safety Outputs"]
        PredEnergy["Predicted Energy (kWh/100km)"]
        PredRange["Estimated Range (km)"]
        FaultProb["Anomaly Probability (%)"]
        FaultClass["Diagnostic State (NORMAL / WARNING / CRITICAL)"]
        SafetyGate["Safety Enforcement Gate (Optimizer Override)"]
    end

    Speed & Accel & Slope & SOC & BT & MT & Power --> Vector
    BT & Volt & Curr & Power & SOC --> DiagVector

    Vector --> XGBEnergy
    Vector --> XGBRange
    DiagVector --> RFModel

    XGBEnergy --> PredEnergy
    XGBRange --> PredRange
    RFModel --> FaultProb
    RFModel --> FaultClass

    FaultClass & FaultProb --> SafetyGate
    PredEnergy & PredRange --> SafetyGate
```

---

## 2. Model 1 & 2: XGBoost Energy & Range Estimators

### 2.1 Feature Definitions
The regressors take a 7-dimensional standardized input vector:
1. `speed_kmh`: Instantaneous ground velocity ($[0, 180]\text{ km/h}$)
2. `acceleration`: Longitudinal acceleration command ($[-4.0, 4.0]\text{ m/s}^2$)
3. `road_slope`: Incline angle ($[-0.30, +0.30]\text{ rad}$)
4. `battery_soc`: Active state of charge ($[0, 100]\%$)
5. `battery_temperature`: Core cell temperature ($[-10, 65]^\circ\text{C}$)
6. `motor_temperature`: Stator winding temperature ($[15, 120]^\circ\text{C}$)
7. `brake`: Deceleration friction/regen blend command ($[0, 1.0]$)

### 2.2 Model Training Architecture
- **Algorithm:** Extreme Gradient Boosting (`xgboost.XGBRegressor`)
- **Loss Function:** Squared Error ($\text{MSE}$)
- **Hyperparameters:**
  - `n_estimators`: $150$
  - `learning_rate`: $0.05$
  - `max_depth`: $5$
  - `subsample`: $0.85$
  - `colsample_bytree`: $0.90$

### 2.3 Actual Saved Training & Validation Metrics
From [`models/training_metrics.json`](file:///D:/EVVERSE/models/training_metrics.json):

| Metric | Energy Predictor | Range Predictor |
| :--- | :--- | :--- |
| **Model Type** | XGBoost Regressor | XGBoost Regressor |
| **Dataset Size** | 400 drive-cycle records | 305 driving-state records |
| **Train / Test Split** | 320 Train / 80 Test ($80/20$) | 244 Train / 61 Test ($80/20$) |
| **Mean Absolute Error (MAE)** | **$0.7316\text{ kWh/100km}$** | **$20.185\text{ km}$** |
| **Root Mean Squared Error (RMSE)**| **$1.0397\text{ kWh/100km}$** | **$33.209\text{ km}$** |
| **Coefficient of Determination ($R^2$)** | **$0.9990$** | **$0.9506$** |

---

## 3. Model 3: Random Forest Supervised Anomaly Classifier

### 3.1 Feature Vector
The fault detector evaluates a 6-dimensional operational vector:
1. `battery_temperature` ($^\circ\text{C}$)
2. `battery_voltage` ($\text{V}$)
3. `battery_current` ($\text{A}$)
4. `motor_power_kw` ($\text{kW}$)
5. `battery_soc` ($\%$)
6. `battery_power_kw` ($\text{kW}$)

### 3.2 Model Training Architecture
- **Algorithm:** `sklearn.ensemble.RandomForestClassifier`
- **Estimator Count:** $100\text{ trees}$
- **Criterion:** Gini Impurity
- **Max Depth:** $8$

### 3.3 Actual Saved Validation Metrics
From [`models/anomaly_metrics.json`](file:///D:/EVVERSE/models/anomaly_metrics.json):

| Metric | Value |
| :--- | :--- |
| **Accuracy** | **$100.0\%$ ($1.000$)** |
| **Normal Precision / Recall** | **$1.000 / 1.000$** |
| **Anomaly Precision / Recall** | **$1.000 / 1.000$** |
| **F1 Score** | **$1.000$** |
| **Validation Confusion Matrix** | $\begin{bmatrix} 250 & 0 \\ 0 & 50 \end{bmatrix}$ ($250$ Nominal, $50$ Anomalous) |

---

## 4. Intelligent Performance Optimizer

The performance optimizer ([`backend/ai/optimizer.py`](file:///D:/EVVERSE/backend/ai/optimizer.py)) evaluates three driving operational modes:
- **ECO Mode:** Throttled acceleration gain ($0.55$), high regenerative capture ($0.95$), targeted speed cap ($80\text{ km/h}$).
- **NORMAL Mode:** Balanced acceleration gain ($0.80$), standard regenerative capture ($0.85$), speed cap ($110\text{ km/h}$).
- **SPORT Mode:** Full acceleration gain ($1.00$), minimal off-throttle regen drag ($0.65$), speed cap ($160\text{ km/h}$).

### Safety Constraint Envelopes (Hard Rules):
The optimizer evaluates physical telemetry before issuing advice:
1. **Low State of Charge:** If $\text{SoC} < 20\% \implies$ `SPORT` mode is marked **RESTRICTED**; `ECO` mode is enforced.
2. **Thermal Stress:** If $T_{\text{bat}} > 55^\circ\text{C}$ or $T_{\text{motor}} > 95^\circ\text{C} \implies$ `SPORT` mode is marked **RESTRICTED** with a `CAUTION REQUIRED` or `SAFETY OVERRIDE` status.
3. **Active Anomaly Detection:** If Random Forest classifier detects a fault $\implies$ High power modes are restricted.

---

## 5. Dataset Limitations & Synthetic Data Disclaimers

> [!IMPORTANT]
> **Academic Integrity & Data Source Disclosure:**
> The datasets utilized for training EVVERSE machine learning models (`data/ev_dataset.csv`, `data/anomaly_dataset.csv`) were **synthetically generated** through parameterized mathematical simulation runs based on standard vehicle physical equations and standard drive-cycle templates (WLTP Class 3, Urban Dynamo).
> 
> The models have **NOT** been trained on physical chassis dynamometer test cell logs or real-world vehicle CAN-bus fleet captures. The high accuracy metrics ($R^2 = 0.999$, Anomaly $F_1 = 1.000$) reflect validation against synthetic multi-variate distributions generated from the underlying differential equations. In real-world deployment, sensor noise, electrochemical hysteresis, cell temperature gradients, and environmental wind gusts would introduce higher variance and residual error.
