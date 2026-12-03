import React from "react";
import {
  BrainCircuit,
  ShieldCheck,
  ShieldAlert,
  AlertTriangle,
  Info,
  TrendingDown,
  Sparkles,
  ArrowRight,
  CheckCircle2,
  Gauge
} from "lucide-react";

export default function PerformanceOptimizerView({
  optimizerResult,
  drivingProfile,
  setDrivingProfile,
  currentStyle,
  setCurrentStyle,
  number
}) {
  return (
    <div className="optimizer-suite">
      <div className="section-header-row">
        <div>
          <span className="eyebrow">ENERGY MINIMIZATION & DRIVE STRATEGY</span>
          <h2 className="section-title">Intelligent Performance Optimizer</h2>
          <p className="section-desc">
            Evaluates driving modes (ECO, NORMAL, SPORT) across real-time road gradient and vehicle state to recommend optimal energy strategies without overriding safety envelopes.
          </p>
        </div>
        <div>
          {optimizerResult?.safety_status === "CRITICAL" ? (
            <span className="safety-badge critical"><ShieldAlert size={15} /> SAFETY OVERRIDE ACTIVE</span>
          ) : optimizerResult?.safety_status === "WARNING" ? (
            <span className="safety-badge warning"><AlertTriangle size={15} /> CAUTION REQUIRED</span>
          ) : (
            <span className="safety-badge normal"><ShieldCheck size={15} /> OPTIMIZATION SAFE</span>
          )}
        </div>
      </div>

      {/* Profile & Style Control Selector Bar */}
      <div className="panel auto-panel">
        <div className="optimizer-controls-bar">
          <div className="opt-control-group">
            <label className="opt-label">DRIVING SCENARIO PROFILE</label>
            <div className="btn-toggle-group">
              {["CITY", "HIGHWAY", "UPHILL", "DOWNHILL"].map((p) => (
                <button
                  key={p}
                  className={`btn-toggle ${drivingProfile === p ? "active" : ""}`}
                  onClick={() => setDrivingProfile(p)}
                >
                  {p}
                </button>
              ))}
            </div>
          </div>

          <div className="opt-control-group">
            <label className="opt-label">ACTIVE BASELINE STRATEGY</label>
            <div className="btn-toggle-group">
              {["ECO", "NORMAL", "SPORT"].map((s) => (
                <button
                  key={s}
                  className={`btn-toggle ${currentStyle === s ? "active" : ""}`}
                  onClick={() => setCurrentStyle(s)}
                >
                  {s}
                </button>
              ))}
            </div>
          </div>
        </div>

        {/* Primary AI Recommendation Banner */}
        {optimizerResult && (
          <div className="recommendation-banner">
            <div className="rec-summary-box">
              <div className="rec-badge-label">RECOMMENDED STRATEGY</div>
              <div
                className="rec-badge-val"
                style={{
                  color:
                    optimizerResult.recommended_driver_style === "ECO" ? "#38ef7d" :
                    optimizerResult.recommended_driver_style === "SPORT" ? "#ff3366" : "#00e5ff"
                }}
              >
                {optimizerResult.recommended_driver_style}
              </div>
              <div className="rec-subtext">
                Baseline Reference: <strong>{optimizerResult.baseline_driver_style}</strong>
              </div>
            </div>

            <div className="rec-stats-row">
              <div className="rec-stat">
                <span>PREDICTED CONSUMPTION</span>
                <strong>{number(optimizerResult.predicted_energy_consumption, 2)} <small>kWh/100km</small></strong>
              </div>
              <div className="rec-stat">
                <span>ESTIMATED RANGE</span>
                <strong>{number(optimizerResult.estimated_range, 1)} <small>km</small></strong>
              </div>
              <div className="rec-stat">
                <span>POTENTIAL SAVINGS</span>
                <strong style={{ color: optimizerResult.energy_savings_kwh_per_100km > 0 ? "#38ef7d" : (optimizerResult.energy_savings_kwh_per_100km < 0 ? "#ff3366" : "#778795") }}>
                  {optimizerResult.energy_savings_kwh_per_100km > 0 ? `+${optimizerResult.energy_savings_kwh_per_100km}` : optimizerResult.energy_savings_kwh_per_100km} <small>kWh/100km</small>
                </strong>
              </div>
              <div className="rec-stat">
                <span>EFFICIENCY DELTA</span>
                <strong style={{ color: optimizerResult.improvement_percentage > 0 ? "#38ef7d" : "#778795" }}>
                  {optimizerResult.improvement_percentage > 0 ? `+${optimizerResult.improvement_percentage}%` : `${optimizerResult.improvement_percentage}%`}
                </strong>
              </div>
            </div>
          </div>
        )}

        {/* Strategy Comparison Cards */}
        {optimizerResult?.alternatives && (
          <div className="alternatives-grid" style={{ marginTop: "18px" }}>
            {optimizerResult.alternatives.map((alt) => (
              <div
                key={alt.driver_style}
                className={`alt-card ${alt.is_recommended ? "recommended" : ""} ${!alt.is_allowed ? "restricted" : ""}`}
              >
                <div className="alt-card-header">
                  <strong>{alt.driver_style} MODE</strong>
                  {alt.is_recommended && <span className="rec-pill">RECOMMENDED</span>}
                  {!alt.is_allowed && <span className="restricted-pill">RESTRICTED</span>}
                </div>

                <div className="alt-metric-row">
                  <span>Predicted Consumption</span>
                  <strong>{number(alt.predicted_energy_kwh_per_100km, 2)} kWh/100km</strong>
                </div>

                <div className="alt-metric-row">
                  <span>Estimated Range</span>
                  <strong>{alt.estimated_range_km ? `${number(alt.estimated_range_km, 1)} km` : "N/A (Regen Profile)"}</strong>
                </div>

                <div className="alt-metric-row">
                  <span>Savings vs Baseline</span>
                  <strong style={{ color: alt.energy_savings_kwh_per_100km > 0 ? "#38ef7d" : (alt.energy_savings_kwh_per_100km < 0 ? "#ff3366" : "#778795") }}>
                    {alt.energy_savings_kwh_per_100km > 0 ? `+${alt.energy_savings_kwh_per_100km} kWh` : `${alt.energy_savings_kwh_per_100km} kWh`}
                  </strong>
                </div>

                {alt.restriction_note && (
                  <div className="alt-restriction-note">
                    <AlertTriangle size={13} /> {alt.restriction_note}
                  </div>
                )}
              </div>
            ))}
          </div>
        )}

        {/* Advisory Reason & Safety Note */}
        {optimizerResult?.recommendation_reason && (
          <div className="advisory-explanation" style={{ marginTop: "18px" }}>
            <Info size={18} color="#00e5ff" />
            <p>
              <strong>AI Advisory Recommendation:</strong> {optimizerResult.recommendation_reason} Note: Driving strategy recommendations are calculated directly on trained XGBoost inference and serve as advisory engineering guidance.
            </p>
          </div>
        )}
      </div>
    </div>
  );
}
