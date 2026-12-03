import React from "react";
import {
  History,
  RefreshCw,
  AlertTriangle,
  Calendar,
  Clock,
  ArrowRight,
  Database,
  FileSpreadsheet
} from "lucide-react";

export default function SimulationHistoryView({
  sessions = [],
  totalSessions = 0,
  selectedSessionId,
  selectedSessionDetail,
  selectSession,
  loadHistory,
  historyLoading,
  historyError,
  historyTab,
  setHistoryTab,
  sessionTelemetryRecords = [],
  sessionPredictions = [],
  sessionOptimizerList = [],
  sessionDiagEvents = [],
  number
}) {
  return (
    <div className="history-suite">
      <div className="section-header-row">
        <div>
          <span className="eyebrow">PERSISTENT TELEMETRY ARCHIVE</span>
          <h2 className="section-title">Simulation History & Session Auditing</h2>
          <p className="section-desc">
            Complete high-fidelity historical runs persisted in SQLite (evverse.db). Inspect discrete telemetry samples, standalone AI predictions, optimizer evaluations, and diagnostic events.
          </p>
        </div>
        <button
          className="btn-refresh-clean"
          onClick={loadHistory}
          disabled={historyLoading}
        >
          <RefreshCw size={13} className={historyLoading ? "spin" : ""} /> Refresh Archive
        </button>
      </div>

      <div className="panel auto-panel">
        {historyError && (
          <div className="error-banner">
            <AlertTriangle size={15} /> {historyError}
          </div>
        )}

        <div className="history-layout">
          {/* Sessions List */}
          <div className="sessions-list-container">
            <div className="sessions-list-header">
              <span>RECORDED RUNS ({totalSessions})</span>
              <span>LIFECYCLE</span>
            </div>

            {sessions.length === 0 ? (
              <div className="empty-history-box">
                No recorded simulation sessions found. Start a simulation in Overview to record persistent runs.
              </div>
            ) : (
              <div className="sessions-scroll">
                {sessions.map((s) => (
                  <div
                    key={s.id}
                    className={`session-item ${selectedSessionId === s.id ? "selected" : ""}`}
                    onClick={() => selectSession(s.id)}
                  >
                    <div className="session-item-left">
                      <strong>Session #{s.id}</strong>
                      <small>
                        <Calendar size={11} /> {s.start_time ? new Date(s.start_time).toLocaleDateString() : "--"}
                        <span style={{ margin: "0 4px" }}>•</span>
                        <Clock size={11} /> {s.total_duration_seconds ? `${s.total_duration_seconds}s` : "--"}
                      </small>
                      <div className="session-item-chips">
                        <span className="chip">{s.driving_profile}</span>
                        <span className="chip">{s.driver_style}</span>
                        <span className="chip">{number(s.total_distance_km, 2)} km</span>
                        <span className="chip">{number(s.ending_soc ?? s.starting_soc, 0)}% SoC</span>
                      </div>
                    </div>

                    <div className="session-item-right">
                      <span className={`status-pill ${s.status.toLowerCase()}`}>
                        {s.status}
                      </span>
                      <ArrowRight size={14} color="#647581" />
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Selected Session Inspector */}
          <div className="session-inspector-container">
            {selectedSessionDetail ? (
              <div className="inspector-content">
                <div className="inspector-header">
                  <div>
                    <h4>Session #{selectedSessionDetail.id} Detailed Record</h4>
                    <small style={{ color: "#778795", fontFamily: "DM Mono", fontSize: "11px" }}>
                      UUID: {selectedSessionDetail.session_uuid}
                    </small>
                  </div>
                  <span className={`status-pill ${selectedSessionDetail.status.toLowerCase()}`}>
                    {selectedSessionDetail.status}
                  </span>
                </div>

                <div className="inspector-stats-grid">
                  <div><span>Duration</span><strong>{number(selectedSessionDetail.total_duration_seconds)} s</strong></div>
                  <div><span>Distance</span><strong>{number(selectedSessionDetail.total_distance_km, 3)} km</strong></div>
                  <div><span>Average Speed</span><strong>{number(selectedSessionDetail.average_speed_kmh)} km/h</strong></div>
                  <div><span>Peak Speed</span><strong>{number(selectedSessionDetail.maximum_speed_kmh)} km/h</strong></div>
                  <div><span>Battery SoC Range</span><strong>{number(selectedSessionDetail.starting_soc, 0)}% → {number(selectedSessionDetail.ending_soc ?? selectedSessionDetail.starting_soc, 0)}%</strong></div>
                  <div><span>Total Energy</span><strong>{number(selectedSessionDetail.total_energy_consumed_kwh, 4)} kWh</strong></div>
                </div>

                {/* Sub-tabs */}
                <div className="inspector-tabs-header">
                  <button
                    className={`tab-btn ${historyTab === "telemetry" ? "active" : ""}`}
                    onClick={() => setHistoryTab("telemetry")}
                  >
                    Telemetry ({sessionTelemetryRecords.length})
                  </button>
                  <button
                    className={`tab-btn ${historyTab === "predictions" ? "active" : ""}`}
                    onClick={() => setHistoryTab("predictions")}
                  >
                    AI Predictions ({sessionPredictions.length})
                  </button>
                  <button
                    className={`tab-btn ${historyTab === "optimizer" ? "active" : ""}`}
                    onClick={() => setHistoryTab("optimizer")}
                  >
                    Optimizer ({sessionOptimizerList.length})
                  </button>
                  <button
                    className={`tab-btn ${historyTab === "diagnostics" ? "active" : ""}`}
                    onClick={() => setHistoryTab("diagnostics")}
                  >
                    Diagnostics ({sessionDiagEvents.length})
                  </button>
                </div>

                <div className="inspector-tab-view">
                  {historyTab === "telemetry" && (
                    <div className="telemetry-table-wrapper">
                      {sessionTelemetryRecords.length === 0 ? (
                        <p className="tab-empty">No telemetry records logged for this session.</p>
                      ) : (
                        <table className="automotive-table">
                          <thead>
                            <tr>
                              <th>Time</th>
                              <th>Speed</th>
                              <th>SoC</th>
                              <th>Voltage</th>
                              <th>Motor Power</th>
                              <th>Motor Temp</th>
                              <th>Distance</th>
                            </tr>
                          </thead>
                          <tbody>
                            {sessionTelemetryRecords.slice(0, 40).map((r) => (
                              <tr key={r.id}>
                                <td>{r.timestamp ? new Date(r.timestamp).toLocaleTimeString() : "--"}</td>
                                <td>{number(r.speed)} km/h</td>
                                <td>{number(r.battery_soc)}%</td>
                                <td>{number(r.battery_voltage)} V</td>
                                <td>{number(r.motor_power_kw)} kW</td>
                                <td>{number(r.motor_temperature)} °C</td>
                                <td>{number(r.distance_km, 3)} km</td>
                              </tr>
                            ))}
                          </tbody>
                        </table>
                      )}
                    </div>
                  )}

                  {historyTab === "predictions" && (
                    <div className="telemetry-table-wrapper">
                      {sessionPredictions.length === 0 ? (
                        <p className="tab-empty">No standalone AI prediction records saved during this session.</p>
                      ) : (
                        <table className="automotive-table">
                          <thead>
                            <tr>
                              <th>Time</th>
                              <th>Profile</th>
                              <th>Style</th>
                              <th>Predicted Energy</th>
                              <th>Estimated Range</th>
                              <th>Source</th>
                            </tr>
                          </thead>
                          <tbody>
                            {sessionPredictions.map((p) => (
                              <tr key={p.id}>
                                <td>{p.timestamp ? new Date(p.timestamp).toLocaleTimeString() : "--"}</td>
                                <td>{p.driving_profile}</td>
                                <td>{p.driver_style}</td>
                                <td>{number(p.predicted_energy_consumption, 2)} kWh/100km</td>
                                <td>{number(p.estimated_range, 1)} km</td>
                                <td>{p.prediction_source}</td>
                              </tr>
                            ))}
                          </tbody>
                        </table>
                      )}
                    </div>
                  )}

                  {historyTab === "optimizer" && (
                    <div className="telemetry-table-wrapper">
                      {sessionOptimizerList.length === 0 ? (
                        <p className="tab-empty">No optimizer evaluations logged during this session.</p>
                      ) : (
                        <table className="automotive-table">
                          <thead>
                            <tr>
                              <th>Time</th>
                              <th>Baseline</th>
                              <th>Recommended</th>
                              <th>Savings</th>
                              <th>Safety Status</th>
                              <th>Reason</th>
                            </tr>
                          </thead>
                          <tbody>
                            {sessionOptimizerList.map((o) => (
                              <tr key={o.id}>
                                <td>{o.timestamp ? new Date(o.timestamp).toLocaleTimeString() : "--"}</td>
                                <td>{o.baseline_driver_style}</td>
                                <td style={{ color: "#38ef7d", fontWeight: 700 }}>{o.recommended_driver_style}</td>
                                <td>+{number(o.energy_savings, 2)} kWh</td>
                                <td><span className={`status-pill ${o.safety_status.toLowerCase()}`}>{o.safety_status}</span></td>
                                <td style={{ maxWidth: "220px" }}>{o.recommendation_reason}</td>
                              </tr>
                            ))}
                          </tbody>
                        </table>
                      )}
                    </div>
                  )}

                  {historyTab === "diagnostics" && (
                    <div className="telemetry-table-wrapper">
                      {sessionDiagEvents.length === 0 ? (
                        <p className="tab-empty" style={{ color: "#38ef7d" }}>✓ No diagnostic faults or anomalies logged during this session.</p>
                      ) : (
                        <div className="faults-scroll-list" style={{ marginTop: "8px" }}>
                          {sessionDiagEvents.map((d) => (
                            <div key={d.id} className={`fault-card ${d.severity.toLowerCase()}`}>
                              <AlertTriangle size={15} />
                              <div className="fault-content">
                                <strong>{d.anomaly_type} ({d.severity}) — Prob: {number(d.probability, 1)}%</strong>
                                <p>{d.description}</p>
                                <small style={{ color: "#778795", fontSize: "10px" }}>{d.timestamp ? new Date(d.timestamp).toLocaleTimeString() : ""}</small>
                              </div>
                            </div>
                          ))}
                        </div>
                      )}
                    </div>
                  )}
                </div>
              </div>
            ) : (
              <div className="empty-inspector-prompt">
                <Database size={32} color="#202e3f" />
                <p>Select any recorded session from the left column to inspect persistent telemetry and AI evaluations.</p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
