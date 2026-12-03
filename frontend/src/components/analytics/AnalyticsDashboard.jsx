import React, { useState, useEffect, useCallback } from "react";
import {
  BarChart3,
  TrendingUp,
  Download,
  AlertTriangle,
  Flame,
  Zap,
  Activity,
  Layers,
  CheckCircle,
  FileText,
  Clock,
  Gauge,
  Cpu,
  RefreshCw,
  GitCompare,
  ArrowRight
} from "lucide-react";
import {
  ResponsiveContainer,
  LineChart,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  Legend,
  CartesianGrid
} from "recharts";
import {
  getAnalyticsOverview,
  getSessionAnalytics,
  compareSessions,
  getEnergyTrends,
  getThermalAnalysis,
  getAiEvaluation,
  getSessionPdfReportUrl
} from "../../services/api";

export default function AnalyticsDashboard({ availableSessions = [] }) {
  const [overview, setOverview] = useState(null);
  const [loadingOverview, setLoadingOverview] = useState(false);
  const [selectedSessionId, setSelectedSessionId] = useState(null);
  const [sessionAnalytics, setSessionAnalytics] = useState(null);
  const [thermalData, setThermalData] = useState(null);
  const [energyTrends, setEnergyTrends] = useState([]);
  const [aiEvaluation, setAiEvaluation] = useState(null);
  const [loadingSession, setLoadingSession] = useState(false);

  // Multi-session comparison
  const [selectedForCompare, setSelectedForCompare] = useState([]);
  const [comparisonResult, setComparisonResult] = useState(null);
  const [comparing, setComparing] = useState(false);
  const [compareError, setCompareError] = useState("");

  const loadOverview = useCallback(async () => {
    setLoadingOverview(true);
    try {
      const data = await getAnalyticsOverview();
      setOverview(data);
    } catch (err) {
      console.error("Failed to load analytics overview:", err);
    } finally {
      setLoadingOverview(false);
    }
  }, []);

  const loadSessionDetails = useCallback(async (sessionId) => {
    if (!sessionId) return;
    setLoadingSession(true);
    try {
      const [analytics, thermal, trends, aiEval] = await Promise.all([
        getSessionAnalytics(sessionId),
        getThermalAnalysis(sessionId),
        getEnergyTrends(sessionId),
        getAiEvaluation(sessionId)
      ]);
      setSessionAnalytics(analytics);
      setThermalData(thermal);
      setEnergyTrends(trends?.datapoints || []);
      setAiEvaluation(aiEval);
    } catch (err) {
      console.error(`Failed to load analytics for session ${sessionId}:`, err);
    } finally {
      setLoadingSession(false);
    }
  }, []);

  useEffect(() => {
    loadOverview();
  }, [loadOverview]);

  useEffect(() => {
    if (availableSessions.length > 0 && !selectedSessionId) {
      const firstId = availableSessions[0].id;
      setSelectedSessionId(firstId);
      loadSessionDetails(firstId);
      if (availableSessions.length >= 2) {
        setSelectedForCompare([availableSessions[0].id, availableSessions[1].id]);
      } else {
        setSelectedForCompare([availableSessions[0].id]);
      }
    }
  }, [availableSessions, selectedSessionId, loadSessionDetails]);

  const handleSelectSession = (id) => {
    setSelectedSessionId(id);
    loadSessionDetails(id);
  };

  const toggleSessionCompare = (id) => {
    setSelectedForCompare((prev) =>
      prev.includes(id) ? prev.filter((item) => item !== id) : [...prev, id]
    );
  };

  const runComparison = async () => {
    if (selectedForCompare.length === 0) return;
    setComparing(true);
    setCompareError("");
    try {
      const res = await compareSessions(selectedForCompare);
      setComparisonResult(res);
    } catch (err) {
      setCompareError(err.message || "Failed to compare sessions");
    } finally {
      setComparing(false);
    }
  };

  return (
    <div className="analytics-suite">
      <div className="section-header-row">
        <div>
          <span className="eyebrow">ENGINEERING BENCHMARKING & FLEET TELEMETRY</span>
          <h2 className="section-title">Advanced Performance Analytics</h2>
          <p className="section-desc">
            Thermodynamic gradient analysis, cross-session energy comparative differentials, and supervised machine learning ground-truth verification.
          </p>
        </div>
        <button
          className="btn-refresh-clean"
          onClick={() => {
            loadOverview();
            if (selectedSessionId) loadSessionDetails(selectedSessionId);
          }}
          disabled={loadingOverview || loadingSession}
        >
          <RefreshCw size={13} className={loadingOverview ? "spin" : ""} /> Refresh Fleet Analytics
        </button>
      </div>

      {/* Fleet Overview KPIs */}
      {overview && (
        <div className="analytics-kpi-grid">
          <div className="analytics-kpi-card">
            <span className="kpi-label">FLEET SESSIONS</span>
            <strong className="kpi-val">{overview.total_sessions}</strong>
            <small className="kpi-sub">Completed & Recorded</small>
          </div>
          <div className="analytics-kpi-card">
            <span className="kpi-label">TOTAL DISTANCE</span>
            <strong className="kpi-val">{overview.total_distance_km?.toFixed(2)} km</strong>
            <small className="kpi-sub">Accumulated Fleet Travel</small>
          </div>
          <div className="analytics-kpi-card">
            <span className="kpi-label">TOTAL ENERGY</span>
            <strong className="kpi-val">{overview.total_energy_kwh?.toFixed(3)} kWh</strong>
            <small className="kpi-sub">Regen: {overview.total_regenerated_energy_kwh?.toFixed(3)} kWh</small>
          </div>
          <div className="analytics-kpi-card">
            <span className="kpi-label">FLEET EFFICIENCY</span>
            <strong className="kpi-val" style={{ color: "#00e5ff" }}>
              {overview.fleet_weighted_efficiency_kwh_per_100km
                ? `${overview.fleet_weighted_efficiency_kwh_per_100km.toFixed(1)} kWh/100km`
                : "N/A"}
            </strong>
            <small className="kpi-sub">Weighted Net Mean</small>
          </div>
        </div>
      )}

      {/* Active Session Audit Selector */}
      <div className="panel auto-panel" style={{ marginTop: "16px" }}>
        <div className="session-selector-bar">
          <span className="selector-label">SELECT SESSION FOR IN-DEPTH AUDIT:</span>
          <div className="selector-pills">
            {availableSessions.map((s) => (
              <button
                key={s.id}
                className={`selector-pill ${selectedSessionId === s.id ? "active" : ""}`}
                onClick={() => handleSelectSession(s.id)}
              >
                #{s.id} ({s.driving_profile} • {s.driver_style})
              </button>
            ))}
            {availableSessions.length === 0 && (
              <span className="no-sessions-msg">No simulation sessions available. Run a simulation first.</span>
            )}
          </div>
        </div>

        {loadingSession && (
          <div className="loading-state-box">
            <RefreshCw size={18} className="spin" color="#00e5ff" />
            <span>Crunching high-resolution thermodynamic and kinematic records...</span>
          </div>
        )}

        {/* Detailed Session Analytics */}
        {sessionAnalytics && !loadingSession && (
          <div className="session-detail-view">
            <div className="session-kpi-banner">
              <div className="banner-title-group">
                <h4>Session #{sessionAnalytics.session_id} Technical Performance Summary</h4>
                <span className={`status-pill ${sessionAnalytics.status?.toLowerCase()}`}>
                  {sessionAnalytics.status}
                </span>
              </div>
              <a
                href={getSessionPdfReportUrl(sessionAnalytics.session_id)}
                target="_blank"
                rel="noreferrer"
                className="btn-download-pdf"
              >
                <Download size={14} /> Download PDF Engineering Report
              </a>
            </div>

            <div className="session-metrics-row">
              <div className="kpi-box">
                <span>DISTANCE TRAVELED</span>
                <strong>{sessionAnalytics.total_distance_km?.toFixed(3)} km</strong>
                <small>Duration: {sessionAnalytics.duration_seconds?.toFixed(1)}s</small>
              </div>
              <div className="kpi-box">
                <span>ENERGY EFFICIENCY</span>
                <strong>
                  {sessionAnalytics.efficiency_kwh_per_100km !== null
                    ? `${sessionAnalytics.efficiency_kwh_per_100km.toFixed(2)} kWh/100km`
                    : "ZERO_DISTANCE"}
                </strong>
                <small>Net Discharged: {sessionAnalytics.net_energy_consumed_kwh?.toFixed(4)} kWh</small>
              </div>
              <div className="kpi-box">
                <span>REGEN CAPTURE</span>
                <strong style={{ color: "#38ef7d" }}>
                  {sessionAnalytics.regeneration_percentage?.toFixed(1)}%
                </strong>
                <small>{sessionAnalytics.total_regenerated_energy_kwh?.toFixed(4)} kWh recovered</small>
              </div>
              <div className="kpi-box">
                <span>VELOCITY PROFILE</span>
                <strong>{sessionAnalytics.average_speed_kmh?.toFixed(1)} km/h</strong>
                <small>Peak: {sessionAnalytics.maximum_speed_kmh?.toFixed(1)} km/h</small>
              </div>
              <div className="kpi-box">
                <span>BATTERY THERMAL</span>
                <strong style={{ color: sessionAnalytics.battery_thermal?.end_temperature > 45 ? "#ff3366" : "#00e5ff" }}>
                  {sessionAnalytics.battery_thermal?.end_temperature?.toFixed(1)} °C
                </strong>
                <small>Rise: +{sessionAnalytics.battery_thermal?.temperature_rise?.toFixed(1)} °C</small>
              </div>
              <div className="kpi-box">
                <span>MOTOR THERMAL</span>
                <strong style={{ color: sessionAnalytics.motor_thermal?.end_temperature > 85 ? "#ff3366" : "#ffb300" }}>
                  {sessionAnalytics.motor_thermal?.end_temperature?.toFixed(1)} °C
                </strong>
                <small>Rise: +{sessionAnalytics.motor_thermal?.temperature_rise?.toFixed(1)} °C</small>
              </div>
            </div>

            {/* Time-series charts */}
            {energyTrends.length > 0 && (
              <div className="charts-split-grid">
                <div className="chart-card">
                  <div className="chart-card-heading">
                    <Activity size={15} color="#00e5ff" />
                    <span>Speed (km/h) & Battery SoC (%) vs Time</span>
                  </div>
                  <div className="chart-render-wrap">
                    <ResponsiveContainer width="100%" height={240}>
                      <LineChart data={energyTrends} margin={{ top: 10, right: 20, left: -10, bottom: 0 }}>
                        <CartesianGrid strokeDasharray="3 3" stroke="#162230" />
                        <XAxis dataKey="time_seconds" stroke="#5a6e82" unit="s" tick={{ fontSize: 11 }} />
                        <YAxis yAxisId="left" stroke="#00e5ff" tick={{ fontSize: 11 }} />
                        <YAxis yAxisId="right" orientation="right" domain={[0, 100]} stroke="#38ef7d" tick={{ fontSize: 11 }} />
                        <Tooltip
                          contentStyle={{ backgroundColor: "#0e1520", borderColor: "#202e3f", borderRadius: "8px", fontSize: "12px" }}
                        />
                        <Legend wrapperStyle={{ fontSize: "11px", paddingTop: "6px" }} />
                        <Line yAxisId="left" type="monotone" dataKey="speed_kmh" stroke="#00e5ff" strokeWidth={2} dot={false} name="Speed (km/h)" />
                        <Line yAxisId="right" type="monotone" dataKey="battery_soc" stroke="#38ef7d" strokeWidth={2} dot={false} name="SoC (%)" />
                      </LineChart>
                    </ResponsiveContainer>
                  </div>
                </div>

                <div className="chart-card">
                  <div className="chart-card-heading">
                    <Flame size={15} color="#ff3366" />
                    <span>Battery & Motor Thermal Dynamics (°C)</span>
                  </div>
                  <div className="chart-render-wrap">
                    <ResponsiveContainer width="100%" height={240}>
                      <LineChart data={energyTrends} margin={{ top: 10, right: 20, left: -10, bottom: 0 }}>
                        <CartesianGrid strokeDasharray="3 3" stroke="#162230" />
                        <XAxis dataKey="time_seconds" stroke="#5a6e82" unit="s" tick={{ fontSize: 11 }} />
                        <YAxis stroke="#5a6e82" tick={{ fontSize: 11 }} />
                        <Tooltip
                          contentStyle={{ backgroundColor: "#0e1520", borderColor: "#202e3f", borderRadius: "8px", fontSize: "12px" }}
                        />
                        <Legend wrapperStyle={{ fontSize: "11px", paddingTop: "6px" }} />
                        <Line type="monotone" dataKey="battery_temp" stroke="#00e5ff" strokeWidth={2} dot={false} name="Battery (°C)" />
                        <Line type="monotone" dataKey="motor_temp" stroke="#ff3366" strokeWidth={2} dot={false} name="Motor (°C)" />
                      </LineChart>
                    </ResponsiveContainer>
                  </div>
                </div>
              </div>
            )}

            {/* AI Prediction Evaluation & Residuals */}
            {aiEvaluation && (
              <div className="ai-eval-card">
                <div className="ai-eval-header">
                  <div className="eval-title">
                    <Cpu size={16} color="#00e5ff" />
                    <span>Machine Learning Accuracy Evaluation (Session #{sessionAnalytics.session_id})</span>
                  </div>
                  <span className={`status-pill ${aiEvaluation.comparability_status?.toLowerCase()}`}>
                    {aiEvaluation.comparability_status}
                  </span>
                </div>

                {aiEvaluation.note && (
                  <div className="eval-note">
                    <AlertTriangle size={14} />
                    <span>{aiEvaluation.note}</span>
                  </div>
                )}

                {aiEvaluation.comparable && (
                  <div className="eval-metrics-row">
                    <div className="eval-metric">
                      <span>ACTUAL OBSERVED</span>
                      <strong>{aiEvaluation.actual_consumption_kwh_per_100km?.toFixed(2)} kWh/100km</strong>
                    </div>
                    <div className="eval-metric">
                      <span>AI MEAN PREDICTED</span>
                      <strong>{aiEvaluation.predicted_consumption_mean_kwh_per_100km?.toFixed(2)} kWh/100km</strong>
                    </div>
                    <div className="eval-metric">
                      <span>PREDICTION ERROR (RESIDUAL)</span>
                      <strong style={{ color: aiEvaluation.absolute_error_kwh_per_100km < 2 ? "#38ef7d" : "#ffb300" }}>
                        {aiEvaluation.absolute_error_kwh_per_100km?.toFixed(2)} kWh/100km ({aiEvaluation.relative_error_percent?.toFixed(1)}%)
                      </strong>
                    </div>
                    <div className="eval-metric">
                      <span>RESIDUAL DIRECTION</span>
                      <span className="direction-badge">{aiEvaluation.error_direction}</span>
                    </div>
                  </div>
                )}
              </div>
            )}
          </div>
        )}
      </div>

      {/* Multi-Session Comparison Matrix */}
      <div className="panel auto-panel" style={{ marginTop: "16px" }}>
        <div className="panel-heading">
          <div className="panel-title-group">
            <GitCompare size={18} color="#00e5ff" />
            <div>
              <h3>Session Comparison Matrix</h3>
              <small style={{ color: "#778795", fontSize: "11px" }}>
                Select multiple simulation runs below to compare side-by-side efficiency, speed, thermal rise, and regeneration dynamics.
              </small>
            </div>
          </div>
          <button
            className="btn btn-primary-automotive"
            onClick={runComparison}
            disabled={comparing || selectedForCompare.length < 2}
          >
            <GitCompare size={14} />
            {comparing ? "Comparing..." : `Compare ${selectedForCompare.length} Selected Sessions`}
          </button>
        </div>

        <div className="compare-body">
          {compareError && (
            <div className="error-banner">
              <AlertTriangle size={15} /> {compareError}
            </div>
          )}

          <div className="compare-checkbox-grid">
            {availableSessions.map((s) => (
              <label
                key={s.id}
                className={`compare-checkbox-item ${selectedForCompare.includes(s.id) ? "checked" : ""}`}
              >
                <input
                  type="checkbox"
                  checked={selectedForCompare.includes(s.id)}
                  onChange={() => toggleSessionCompare(s.id)}
                />
                <div>
                  <strong>Session #{s.id}</strong>
                  <span>{s.driving_profile} • {s.driver_style} • {s.total_distance_km?.toFixed(2)} km</span>
                </div>
              </label>
            ))}
          </div>

          {comparisonResult && (
            <div className="comparison-results-container">
              {comparisonResult.comparability_warnings?.length > 0 && (
                <div className="compare-warnings-box">
                  <strong>Comparability Warnings:</strong>
                  <ul>
                    {comparisonResult.comparability_warnings.map((w, i) => (
                      <li key={i}><AlertTriangle size={12} /> {w}</li>
                    ))}
                  </ul>
                </div>
              )}

              <div className="table-responsive-wrapper">
                <table className="automotive-table">
                  <thead>
                    <tr>
                      <th>Session</th>
                      <th>Profile / Style</th>
                      <th>Distance</th>
                      <th>Duration</th>
                      <th>Avg Speed</th>
                      <th>Efficiency</th>
                      <th>Net Energy</th>
                      <th>Regen %</th>
                      <th>Δ Batt Temp</th>
                      <th>Status</th>
                    </tr>
                  </thead>
                  <tbody>
                    {comparisonResult.sessions?.map((s) => (
                      <tr key={s.session_id}>
                        <td style={{ fontWeight: 700, color: "#00e5ff" }}>#{s.session_id}</td>
                        <td>{s.driving_profile} / {s.driver_style}</td>
                        <td>{s.total_distance_km?.toFixed(3)} km</td>
                        <td>{s.duration_seconds?.toFixed(0)} s</td>
                        <td>{s.average_speed_kmh?.toFixed(1)} km/h</td>
                        <td style={{ fontWeight: 600 }}>
                          {s.efficiency_kwh_per_100km !== null
                            ? `${s.efficiency_kwh_per_100km.toFixed(2)} kWh/100km`
                            : "ZERO_DIST"}
                        </td>
                        <td>{s.net_energy_consumed_kwh?.toFixed(4)} kWh</td>
                        <td style={{ color: "#38ef7d" }}>{s.regeneration_percentage?.toFixed(1)}%</td>
                        <td>+{s.battery_thermal?.temperature_rise?.toFixed(1)} °C</td>
                        <td><span className={`status-pill ${s.status?.toLowerCase()}`}>{s.status}</span></td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>

              {comparisonResult.differentials && (
                <div className="differentials-banner">
                  <div className="diff-header">
                    <TrendingUp size={15} color="#00e5ff" />
                    <span>Cross-Session Differential Analysis (Baseline Session #{comparisonResult.differentials.baseline_session_id})</span>
                  </div>
                  <div className="diff-items-grid">
                    {comparisonResult.differentials.comparisons?.map((c) => (
                      <div key={c.session_id} className="diff-item-box">
                        <strong>Session #{c.session_id} vs Baseline</strong>
                        <div>
                          <span>Efficiency Delta:</span>
                          <strong style={{ color: c.efficiency_delta_kwh_per_100km < 0 ? "#38ef7d" : "#ff3366" }}>
                            {c.efficiency_delta_kwh_per_100km > 0 ? `+${c.efficiency_delta_kwh_per_100km?.toFixed(2)}` : c.efficiency_delta_kwh_per_100km?.toFixed(2)} kWh/100km
                          </strong>
                        </div>
                        <div>
                          <span>Speed Delta:</span>
                          <strong>{c.speed_delta_kmh > 0 ? `+${c.speed_delta_kmh?.toFixed(1)}` : c.speed_delta_kmh?.toFixed(1)} km/h</strong>
                        </div>
                        <div>
                          <span>Thermal Rise Delta:</span>
                          <strong>{c.battery_temp_rise_delta > 0 ? `+${c.battery_temp_rise_delta?.toFixed(1)}` : c.battery_temp_rise_delta?.toFixed(1)} °C</strong>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
