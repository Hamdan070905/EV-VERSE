import React from "react";
import {
  BrainCircuit,
  Sparkles,
  TrendingDown,
  ShieldCheck,
  ShieldAlert,
  AlertTriangle,
  Cpu,
  CheckCircle2,
  Activity,
  Layers,
  Info
} from "lucide-react";
import MetricCard from "../dashboard/MetricCard";

export default function AiIntelligenceView({
  telemetry,
  aiOnline,
  number,
  statusColor,
  aiStatusColor
}) {
  const t = telemetry || {};
  const ai = t.ai || {};

  return (
    <div className="ai-intelligence-suite">
      <div className="section-header-row">
        <div>
          <span className="eyebrow">PREDICTIVE ANALYTICS & INFERENCE ENGINE</span>
          <h2 className="section-title">AI Intelligence & Powertrain Diagnostics</h2>
          <p className="section-desc">
            Dual-pipeline machine learning integration: Gradient-boosted XGBoost models for live energy consumption & driving range prediction alongside a Random Forest supervised anomaly classifier.
          </p>
        </div>
        <div className="status-chip-group">
          <span className={`automotive-chip ${aiOnline ? "chip-online" : "chip-offline"}`}>
            XGBOOST REGRESSOR: {aiOnline ? "LOADED & ACTIVE" : "OFFLINE"}
          </span>
          <span className="automotive-chip">RANDOM FOREST FAULT DETECTOR: RUNNING</span>
        </div>
      </div>

      {/* AI Key Prediction Metrics */}
      <div className="ai-metrics-grid">
        <MetricCard
          title="AI PREDICTED RANGE"
          value={number(ai.estimated_range_km, 1)}
          unit="km"
          icon={Sparkles}
          color="#00e5ff"
          subtitle={ai.range_status || "Dynamic XGBoost model"}
        />
        <MetricCard
          title="AI PREDICTED CONSUMPTION"
          value={number(ai.predicted_energy_kwh_per_100km, 2)}
          unit="kWh/100km"
          icon={TrendingDown}
          color="#a78bfa"
          subtitle="Trip efficiency forecast"
        />
        <MetricCard
          title="ANOMALY PROBABILITY"
          value={number(ai.anomaly_probability, 1)}
          unit="%"
          icon={Activity}
          color={aiStatusColor}
          subtitle="Random Forest confidence"
          status={ai.overall_status === "CRITICAL" ? "critical" : ai.overall_status === "WARNING" ? "warning" : "normal"}
        />
        <MetricCard
          title="AI SYSTEM STATUS"
          value={ai.ai_prediction || "NORMAL"}
          unit=""
          icon={ShieldCheck}
          color={aiStatusColor}
          subtitle={`Overall: ${ai.overall_status || "NOMINAL"}`}
          status={ai.overall_status === "CRITICAL" ? "critical" : ai.overall_status === "WARNING" ? "warning" : "normal"}
        />
      </div>

      {/* Model Architecture & Diagnostics Details */}
      <div className="ai-split-grid">
        {/* Left: Random Forest Fault Detector & Supervised Diagnostics */}
        <div className="panel auto-panel">
          <div className="panel-heading">
            <div className="panel-title-group">
              <Cpu size={18} color="#00e5ff" />
              <h3>Random Forest Fault Tree & Anomaly Classifier</h3>
            </div>
            <span className={`status-pill ${ai.overall_status?.toLowerCase() || "normal"}`}>
              {ai.overall_status || "NORMAL"}
            </span>
          </div>

          <div className="ai-diagnostics-body">
            <div className="ai-diag-banner" style={{ borderColor: aiStatusColor }}>
              <div className="diag-banner-inner">
                {ai.is_anomaly ? (
                  <ShieldAlert size={28} color={aiStatusColor} />
                ) : (
                  <CheckCircle2 size={28} color="#38ef7d" />
                )}
                <div>
                  <span className="diag-eyebrow">SUPERVISED ML CLASSIFIER</span>
                  <h4 style={{ color: aiStatusColor, margin: "2px 0 0" }}>
                    {ai.is_anomaly ? `POWERTRAIN FAULT DETECTED: ${ai.ai_prediction}` : "ALL DIAGNOSTIC METRICS NOMINAL"}
                  </h4>
                  <small style={{ color: "#778795" }}>
                    Inference window: 100ms • Trained on cell overvoltages, thermal runaway, motor overheating & inverter faults.
                  </small>
                </div>
              </div>
            </div>

            <div className="diag-faults-container">
              <div className="fault-container-header">
                <span>ACTIVE DIAGNOSTIC EVENTS ({ai.faults ? ai.faults.length : 0})</span>
                <span>SEVERITY</span>
              </div>

              {ai.faults && ai.faults.length > 0 ? (
                <div className="faults-scroll-list">
                  {ai.faults.map((f, i) => (
                    <div key={i} className={`fault-card ${f.severity.toLowerCase()}`}>
                      <AlertTriangle size={16} />
                      <div className="fault-content">
                        <strong>{f.type}</strong>
                        <p>{f.message}</p>
                      </div>
                      <span className={`severity-badge ${f.severity.toLowerCase()}`}>
                        {f.severity}
                      </span>
                    </div>
                  ))}
                </div>
              ) : (
                <div className="empty-faults-box">
                  <CheckCircle2 size={22} color="#38ef7d" />
                  <div>
                    <strong>Zero Powertrain Anomalies Detected</strong>
                    <p>Battery temperature, cell balance, stator winding temperature and DC bus currents are strictly within ISO-safe operating envelopes.</p>
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>

        {/* Right: XGBoost Feature Vector & Model Telemetry */}
        <div className="panel auto-panel">
          <div className="panel-heading">
            <div className="panel-title-group">
              <BrainCircuit size={18} color="#00e5ff" />
              <h3>XGBoost Inference Feature Vector</h3>
            </div>
            <span className="badge-eng">REAL-TIME INFERENCE</span>
          </div>

          <div className="features-table-container">
            <div className="feature-row">
              <span className="feat-name">Road Vehicle Velocity</span>
              <strong className="feat-val">{number(t.speed_kmh, 1)} km/h</strong>
            </div>
            <div className="feature-row">
              <span className="feat-name">Acceleration Throttle Demand</span>
              <strong className="feat-val">{number(t.acceleration, 2)}</strong>
            </div>
            <div className="feature-row">
              <span className="feat-name">Road Incline Gradient (Slope)</span>
              <strong className="feat-val">{number(t.road_slope, 3)} rad</strong>
            </div>
            <div className="feature-row">
              <span className="feat-name">Active Battery State of Charge (SoC)</span>
              <strong className="feat-val">{number(t.battery_soc, 1)}%</strong>
            </div>
            <div className="feature-row">
              <span className="feat-name">Battery Core Temperature</span>
              <strong className="feat-val">{number(t.battery_temperature, 1)} °C</strong>
            </div>
            <div className="feature-row">
              <span className="feat-name">Motor Stator Temperature</span>
              <strong className="feat-val">{number(t.motor_temperature, 1)} °C</strong>
            </div>
            <div className="feature-row">
              <span className="feat-name">Braking Deceleration Command</span>
              <strong className="feat-val">{number(t.brake, 2)}</strong>
            </div>
          </div>

          <div className="ai-architecture-note">
            <Info size={16} color="#00e5ff" />
            <p>
              XGBoost regressor operates with gradient-boosted decision trees trained on WLTP drive cycles and mountain gradient profiles to calculate non-linear energy loss and range estimation.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
