import { useCallback, useEffect, useRef, useState, lazy, Suspense } from "react";
import {
  Activity, BatteryCharging, CarFront, Cpu, Gauge,
  Play, Square, RotateCcw, Thermometer, Zap,
  Radio, AlertTriangle, Navigation, BrainCircuit,
  ShieldAlert, Sparkles, TrendingDown, CheckCircle2,
  Info, Database, RefreshCw, History, Calendar, Clock,
  ArrowRight, ShieldCheck, ChevronDown, ChevronUp,
  LayoutDashboard, BarChart3, FileText, Settings,
  Sliders, Layers, Terminal
} from "lucide-react";

import MetricCard from "./components/dashboard/MetricCard";
import PowertrainIntelligence from "./components/powertrain/PowertrainIntelligence";
import AiIntelligenceView from "./components/ai/AiIntelligenceView";
import PerformanceOptimizerView from "./components/optimizer/PerformanceOptimizerView";
import SimulationHistoryView from "./components/history/SimulationHistoryView";
import EngineeringReportsView from "./components/reports/EngineeringReportsView";

// Lazy-loaded heavy modules for maximum bundle efficiency
const Vehicle3D = lazy(() => import("./components/vehicle/Vehicle3D"));
const AnalyticsDashboard = lazy(() => import("./components/analytics/AnalyticsDashboard"));

import {
  getHealth,
  getStatus,
  startSimulation,
  stopSimulation,
  resetSimulation,
  updateControls,
  optimizeDrivingStrategy,
  getHistorySessions,
  getSessionSummary,
  getSessionTelemetry,
  getSessionPredictions,
  getSessionOptimizer,
  getSessionDiagnostics,
  getDatabaseStats,
  WS_URL
} from "./services/api";

function App() {
  const [activeTab, setActiveTab] = useState("overview"); // overview, digital-twin, powertrain, ai, optimizer, history, analytics, reports
  const [backend, setBackend] = useState("Checking");
  const [aiOnline, setAiOnline] = useState(false);
  const [running, setRunning] = useState(false);
  const [telemetry, setTelemetry] = useState(null);
  const [controls, setControls] = useState({
    acceleration: 0.5,
    road_slope: 0,
    brake: 0,
  });
  const [error, setError] = useState("");
  const [history, setHistory] = useState([]);
  const socketRef = useRef(null);
  const isWsConnectedRef = useRef(false);

  // Phase 4: Optimizer State
  const [drivingProfile, setDrivingProfile] = useState("CITY");
  const [currentStyle, setCurrentStyle] = useState("NORMAL");
  const [optimizerResult, setOptimizerResult] = useState(null);
  const [optimizing, setOptimizing] = useState(false);
  const [optimizerError, setOptimizerError] = useState("");

  // Phase 5: Simulation History State
  const [sessions, setSessions] = useState([]);
  const [totalSessions, setTotalSessions] = useState(0);
  const [selectedSessionId, setSelectedSessionId] = useState(null);
  const [selectedSessionDetail, setSelectedSessionDetail] = useState(null);
  const [sessionTelemetryRecords, setSessionTelemetryRecords] = useState([]);
  const [sessionPredictions, setSessionPredictions] = useState([]);
  const [sessionOptimizerList, setSessionOptimizerList] = useState([]);
  const [sessionDiagEvents, setSessionDiagEvents] = useState([]);
  const [historyLoading, setHistoryLoading] = useState(false);
  const [historyError, setHistoryError] = useState("");
  const [historyTab, setHistoryTab] = useState("telemetry");
  const [dbStats, setDbStats] = useState(null);

  const refreshStatus = useCallback(async () => {
    try {
      const result = await getStatus();
      setRunning(result.running);
      if (result.controls) setControls(result.controls);

      if (!isWsConnectedRef.current) {
        if (result.telemetry) {
          setTelemetry(result.telemetry);
        } else if (result.running === false && !result.telemetry) {
          setTelemetry(null);
        }
      }
    } catch {
      setBackend("Offline");
      setAiOnline(false);
    }
  }, []);

  const loadHistory = useCallback(async () => {
    setHistoryLoading(true);
    setHistoryError("");
    try {
      const data = await getHistorySessions(20, 0);
      setSessions(data.sessions || []);
      setTotalSessions(data.total || 0);

      const stats = await getDatabaseStats();
      setDbStats(stats);
    } catch (err) {
      setHistoryError(err.message || "Failed to load simulation history");
    } finally {
      setHistoryLoading(false);
    }
  }, []);

  const selectSession = useCallback(async (sessionId) => {
    setSelectedSessionId(sessionId);
    try {
      const [detail, tel, preds, opts, diags] = await Promise.all([
        getSessionSummary(sessionId),
        getSessionTelemetry(sessionId, 50, 0),
        getSessionPredictions(sessionId),
        getSessionOptimizer(sessionId),
        getSessionDiagnostics(sessionId)
      ]);
      setSelectedSessionDetail(detail);
      setSessionTelemetryRecords(tel.records || []);
      setSessionPredictions(preds.predictions || []);
      setSessionOptimizerList(opts.recommendations || []);
      setSessionDiagEvents(diags.events || []);
    } catch {
      setHistoryError(`Failed to load details for session #${sessionId}`);
    }
  }, []);

  useEffect(() => {
    getHealth()
      .then((data) => {
        setBackend("Online");
        setAiOnline(Boolean(data.ai_available));
      })
      .catch(() => {
        setBackend("Offline");
        setAiOnline(false);
      });

    refreshStatus();
    loadHistory();

    const timer = setInterval(refreshStatus, 1000);
    return () => clearInterval(timer);
  }, [refreshStatus, loadHistory]);

  // Phase 4: Trigger Optimizer Evaluation
  const runOptimization = useCallback(async (profile, style, slope, soc) => {
    setOptimizing(true);
    setOptimizerError("");
    try {
      const res = await optimizeDrivingStrategy({
        driving_profile: profile,
        current_driver_style: style,
        road_slope: Number(slope) || 0.0,
        battery_soc: Number(soc) || 90.0,
      });
      setOptimizerResult(res);
    } catch (err) {
      setOptimizerError(err.message || "Optimization evaluation failed");
    } finally {
      setOptimizing(false);
    }
  }, []);

  useEffect(() => {
    const soc = telemetry?.battery_soc ?? 90;
    const slope = controls.road_slope ?? 0;
    runOptimization(drivingProfile, currentStyle, slope, soc);
  }, [drivingProfile, currentStyle, controls.road_slope, runOptimization]);

  useEffect(() => {
    let socket = null;
    let reconnectTimer = null;
    let isDisposed = false;

    const connect = () => {
      if (isDisposed) return;

      try {
        socket = new WebSocket(WS_URL);
        socketRef.current = socket;

        socket.onopen = () => {
          if (isDisposed) {
            socket.close();
            return;
          }
          isWsConnectedRef.current = true;
          setBackend("Online");
        };

        socket.onmessage = (event) => {
          if (isDisposed) return;

          try {
            const packet = JSON.parse(event.data);

            if (typeof packet.running === "boolean") {
              setRunning(packet.running);
            }

            let data = null;
            if (packet.type === "telemetry" && packet.data) {
              data = packet.data;
            } else if (packet.speed_kmh !== undefined) {
              data = packet;
            }

            if (data) {
              setTelemetry(data);
              if (data.ai?.available !== undefined) {
                setAiOnline(data.ai.available);
              }
              setHistory((previous) => [
                ...previous.slice(-39),
                {
                  time: Number(data.time ?? 0).toFixed(1),
                  speed: Number(data.speed_kmh ?? 0),
                  soc: Number(data.battery_soc ?? 0),
                },
              ]);
            }
          } catch {
            // Ignore malformed packets.
          }
        };

        socket.onclose = () => {
          isWsConnectedRef.current = false;
          socketRef.current = null;
          if (!isDisposed) {
            reconnectTimer = setTimeout(connect, 2000);
          }
        };

        socket.onerror = () => {
          isWsConnectedRef.current = false;
        };
      } catch {
        if (!isDisposed) {
          reconnectTimer = setTimeout(connect, 2000);
        }
      }
    };

    connect();

    return () => {
      isDisposed = true;
      isWsConnectedRef.current = false;
      if (reconnectTimer) clearTimeout(reconnectTimer);
      if (socket) {
        socket.onopen = null;
        socket.onmessage = null;
        socket.onclose = null;
        socket.onerror = null;
        socket.close();
      }
      socketRef.current = null;
    };
  }, []);

  async function handleAction(action) {
    setError("");
    try {
      const result = await action();
      if (result?.success === false) {
        throw new Error(result.message || "Operation failed");
      }
      if (action === resetSimulation) {
        setTelemetry(null);
        setHistory([]);
      }
      await refreshStatus();
      if (action === stopSimulation || action === resetSimulation) {
        setTimeout(loadHistory, 600);
      }
    } catch (err) {
      setError(err.message || "Backend request failed");
    }
  }

  async function changeControl(name, value) {
    const next = { ...controls, [name]: Number(value) };
    setControls(next);
    try {
      await updateControls(next);
    } catch (err) {
      setError(err.message);
    }
  }

  const t = telemetry || {};
  const ai = t.ai || {};
  const number = (value, digits = 1) =>
    Number.isFinite(Number(value)) ? Number(value).toFixed(digits) : "--";

  const statusColor =
    t.thermal_status === "CRITICAL" ? "#ff3366" :
    t.thermal_status === "WARNING" ? "#ffb300" : "#00e5ff";

  const aiStatusColor =
    ai.overall_status === "CRITICAL" ? "#ff3366" :
    ai.overall_status === "WARNING" ? "#ffb300" : "#38ef7d";

  // Navigation Items
  const navTabs = [
    { id: "overview", label: "Overview", icon: LayoutDashboard },
    { id: "digital-twin", label: "Digital Twin", icon: CarFront },
    { id: "powertrain", label: "Battery & Powertrain", icon: Zap },
    { id: "ai", label: "AI Intelligence", icon: BrainCircuit },
    { id: "optimizer", label: "Performance Optimizer", icon: Gauge },
    { id: "history", label: "Simulation History", icon: History },
    { id: "analytics", label: "Advanced Analytics", icon: BarChart3 },
    { id: "reports", label: "Engineering Reports", icon: FileText },
  ];

  return (
    <div className="app-shell">
      {/* Top Engineering App Bar */}
      <header className="topbar">
        <div className="brand">
          <div className="brand-icon">
            <Zap size={22} />
          </div>
          <div className="brand-text">
            <h1>EVVERSE<span>.</span></h1>
            <p>AUTOMOTIVE DIGITAL TWIN PLATFORM</p>
          </div>
        </div>

        {/* Real-time System Status Cluster */}
        <div className="system-status-cluster">
          <div className="status-item">
            <span className={`status-dot ${backend === "Online" ? "online" : "offline"}`} />
            <span>API {backend}</span>
          </div>
          <div className="status-separator" />
          <div className="status-item">
            <Database size={14} color="#00e5ff" />
            <span style={{ color: "#00e5ff" }}>
              DB: {totalSessions} SESSIONS
            </span>
          </div>
          <div className="status-separator" />
          <div className="status-item">
            <BrainCircuit size={14} color={aiOnline ? "#38ef7d" : "#6c7d93"} />
            <span style={{ color: aiOnline ? "#38ef7d" : "#6c7d93" }}>
              AI: {aiOnline ? "MODELS ACTIVE" : "OFFLINE"}
            </span>
          </div>
          <div className="status-separator" />
          <div className="status-item live-pulse-item">
            <span className={`sim-state-badge ${running ? "running" : "idle"}`}>
              {running ? "● SIMULATION STREAMING" : "○ SIMULATION IDLE"}
            </span>
          </div>
        </div>
      </header>

      {/* Main Automotive Engineering Navigation Bar */}
      <nav className="automotive-nav">
        {navTabs.map((tab) => {
          const Icon = tab.icon;
          return (
            <button
              key={tab.id}
              className={`nav-tab-btn ${activeTab === tab.id ? "active" : ""}`}
              onClick={() => setActiveTab(tab.id)}
            >
              <Icon size={16} />
              <span>{tab.label}</span>
            </button>
          );
        })}
      </nav>

      {/* Global Vehicle Control Action Bar */}
      <section className="simulation-control-header">
        <div className="header-meta">
          <span className="eyebrow">
            {navTabs.find((t) => t.id === activeTab)?.label.toUpperCase()} / CONTROL CENTER
          </span>
          <h2 className="workspace-title">
            {activeTab === "overview" && "Vehicle Intelligence & Live Telemetry"}
            {activeTab === "digital-twin" && "Interactive 3D Electric Vehicle Digital Twin"}
            {activeTab === "powertrain" && "High-Voltage Battery & Drivetrain Architecture"}
            {activeTab === "ai" && "AI Predictive Intelligence & Fault Detection"}
            {activeTab === "optimizer" && "Intelligent Performance Optimizer"}
            {activeTab === "history" && "Persistent Session History & Telemetry Logs"}
            {activeTab === "analytics" && "Advanced Performance Analytics & Differentials"}
            {activeTab === "reports" && "Automotive PDF Engineering Verification Reports"}
          </h2>
        </div>

        <div className="simulation-action-cluster">
          <button
            className={`btn-control btn-start ${running ? "btn-disabled" : ""}`}
            onClick={() => handleAction(startSimulation)}
            disabled={running}
          >
            <Play size={15} fill="currentColor" /> Start Run
          </button>
          <button
            className={`btn-control btn-stop ${!running ? "btn-disabled" : ""}`}
            onClick={() => handleAction(stopSimulation)}
            disabled={!running}
          >
            <Square size={14} fill="currentColor" /> Stop
          </button>
          <button
            className="btn-control btn-reset"
            onClick={() => handleAction(resetSimulation)}
          >
            <RotateCcw size={14} /> Reset
          </button>
        </div>
      </section>

      {error && (
        <div className="error-banner">
          <AlertTriangle size={16} />
          <span>{error}</span>
        </div>
      )}

      {/* ========================================================= */}
      {/* SECTION 1: OVERVIEW */}
      {/* ========================================================= */}
      {activeTab === "overview" && (
        <div className="overview-container">
          {/* Executive KPI Metric Cards */}
          <div className="metric-grid">
            <MetricCard
              title="VEHICLE SPEED"
              value={number(t.speed_kmh, 1)}
              unit="km/h"
              icon={Gauge}
              color="#00e5ff"
              subtitle="Ground road velocity"
            />
            <MetricCard
              title="BATTERY CHARGE"
              value={number(t.battery_soc, 1)}
              unit="%"
              icon={BatteryCharging}
              color="#38ef7d"
              subtitle="State of charge"
            />
            <MetricCard
              title="AI ESTIMATED RANGE"
              value={number(ai.estimated_range_km, 1)}
              unit="km"
              icon={Sparkles}
              color="#00e5ff"
              subtitle={ai.range_status || "Dynamic XGBoost model"}
            />
            <MetricCard
              title="AI CONSUMPTION"
              value={number(ai.predicted_energy_kwh_per_100km, 2)}
              unit="kWh/100km"
              icon={TrendingDown}
              color="#a78bfa"
              subtitle="Forecast trip efficiency"
            />
          </div>

          {/* Overview Primary Split: Digital Twin Preview + Powertrain Intelligence */}
          <div className="overview-split-grid">
            {/* 3D Vehicle Preview Panel */}
            <div className="panel auto-panel">
              <div className="panel-heading">
                <div className="panel-title-group">
                  <CarFront size={18} color="#00e5ff" />
                  <h3>Vehicle Digital Twin</h3>
                </div>
                <div className="heading-actions">
                  <span className="live-label">{running ? "● LIVE" : "○ STANDBY"}</span>
                  <button className="btn-link" onClick={() => setActiveTab("digital-twin")}>
                    Fullscreen View <ArrowRight size={13} />
                  </button>
                </div>
              </div>

              <div className="vehicle-stage-overview">
                <Suspense fallback={<div className="canvas-loader">Initializing WebGL Engine...</div>}>
                  <Vehicle3D
                    speed={Number(t.speed_kmh) || 0}
                    acceleration={Number(t.acceleration) || 0}
                    roadSlope={Number(controls.road_slope) || 0}
                    brake={Number(controls.brake) || 0}
                    soc={Number(t.battery_soc ?? 90)}
                    motorKw={Number(t.motor_power_kw) || 0}
                    motorTemp={Number(t.motor_temperature) || 25}
                    thermalStatus={ai.overall_status === "CRITICAL" ? "CRITICAL" : (t.thermal_status || "NORMAL")}
                  />
                </Suspense>
                <div className="vehicle-stage-caption">EVVERSE / DUAL MOTOR DIGITAL TWIN</div>
              </div>

              <div className="vehicle-odometer-row">
                <div className="odo-item">
                  <span>TIME</span>
                  <strong>{number(t.time, 1)} s</strong>
                </div>
                <div className="odo-item">
                  <span>DISTANCE</span>
                  <strong>{number(t.distance_km, 3)} km</strong>
                </div>
                <div className="odo-item">
                  <span>ENERGY CONSUMED</span>
                  <strong>{number(t.battery_energy_kwh, 3)} kWh</strong>
                </div>
                <div className="odo-item">
                  <span>REGENERATED</span>
                  <strong style={{ color: "#38ef7d" }}>{number(t.regenerative_energy_kwh, 4)} kWh</strong>
                </div>
              </div>
            </div>

            {/* Powertrain & Diagnostics Quick Summary */}
            <div className="panel auto-panel">
              <div className="panel-heading">
                <div className="panel-title-group">
                  <Activity size={18} color="#00e5ff" />
                  <h3>Telemetry & Diagnostics</h3>
                </div>
                <button className="btn-link" onClick={() => setActiveTab("powertrain")}>
                  Full Architecture <ArrowRight size={13} />
                </button>
              </div>

              <div className="overview-telemetry-list">
                <div className="telemetry-stat-row">
                  <span>DC Terminal Voltage</span>
                  <strong>{number(t.battery_voltage, 1)} V</strong>
                </div>
                <div className="telemetry-stat-row">
                  <span>DC Pack Current</span>
                  <strong style={{ color: Number(t.battery_current) < 0 ? "#38ef7d" : "#f0f6fc" }}>
                    {number(t.battery_current, 1)} A
                  </strong>
                </div>
                <div className="telemetry-stat-row">
                  <span>Motor Mechanical Power</span>
                  <strong>{number(t.motor_power_kw, 1)} kW <small>(Max 150 kW)</small></strong>
                </div>
                <div className="telemetry-stat-row">
                  <span>Battery Electrical Power</span>
                  <strong>{number(t.battery_power_kw, 1)} kW <small>(P_bat = V*I)</small></strong>
                </div>
                <div className="telemetry-stat-row">
                  <span>Battery Temperature</span>
                  <strong style={{ color: Number(t.battery_temperature) > 45 ? "#ff3366" : "#00e5ff" }}>
                    {number(t.battery_temperature, 1)} °C
                  </strong>
                </div>
                <div className="telemetry-stat-row">
                  <span>Motor Temperature</span>
                  <strong style={{ color: Number(t.motor_temperature) > 85 ? "#ff3366" : "#ffb300" }}>
                    {number(t.motor_temperature, 1)} °C
                  </strong>
                </div>
                <div className="telemetry-stat-row">
                  <span>Battery Health (SOH)</span>
                  <strong style={{ color: "#38ef7d" }}>
                    {number(t.battery_soh, 4)}% <small className="soh-badge">PHYSICS</small>
                  </strong>
                </div>
              </div>

              {/* Anomaly Badge */}
              <div className="ai-diag-card-compact" style={{ borderColor: aiStatusColor }}>
                <div className="compact-diag-header">
                  {ai.is_anomaly ? <ShieldAlert size={18} color={aiStatusColor} /> : <CheckCircle2 size={18} color="#38ef7d" />}
                  <div>
                    <span className="compact-title">AI SUPERVISED DIAGNOSTICS</span>
                    <strong style={{ color: aiStatusColor }}>
                      {ai.is_anomaly ? `FAULT DETECTED (${ai.overall_status})` : "ALL POWERTRAIN METRICS NOMINAL"}
                    </strong>
                  </div>
                  <span className="badge-eng">{ai.ai_prediction || "NORMAL"}</span>
                </div>
              </div>
            </div>
          </div>

          {/* Controls & Live Speed Sparkline */}
          <div className="overview-bottom-grid">
            <div className="panel auto-panel controls-card">
              <div className="panel-heading">
                <div className="panel-title-group">
                  <Sliders size={18} color="#00e5ff" />
                  <h3>Driving Dynamics Controls</h3>
                </div>
              </div>

              <div className="controls-inputs">
                {[
                  { key: "acceleration", label: "Acceleration (Throttle)", min: 0, max: 1, step: 0.05, unit: "%" },
                  { key: "brake", label: "Braking Force (Regen / Friction)", min: 0, max: 1, step: 0.05, unit: "%" },
                  { key: "road_slope", label: "Road Gradient (Slope)", min: -0.3, max: 0.3, step: 0.01, unit: "" },
                ].map((control) => (
                  <div className="control-slider-block" key={control.key}>
                    <div className="slider-label-row">
                      <span>{control.label}</span>
                      <strong className="slider-val">
                        {control.key === "road_slope"
                          ? `${(controls[control.key] * 100).toFixed(1)}% (${(controls[control.key] * 57.2958).toFixed(1)}°)`
                          : `${(controls[control.key] * 100).toFixed(0)}%`}
                      </strong>
                    </div>
                    <input
                      type="range"
                      className="automotive-range"
                      min={control.min}
                      max={control.max}
                      step={control.step}
                      value={controls[control.key]}
                      onChange={(e) => changeControl(control.key, e.target.value)}
                    />
                  </div>
                ))}
              </div>
            </div>

            <div className="panel auto-panel live-chart-card">
              <div className="panel-heading">
                <div className="panel-title-group">
                  <Activity size={18} color="#00e5ff" />
                  <h3>Real-Time Speed Velocity Profile</h3>
                </div>
                <span className="badge-eng">SAMPLES: {history.length}</span>
              </div>

              <div className="live-sparkline-area">
                {history.length > 1 ? (
                  <svg viewBox="0 0 600 160" preserveAspectRatio="none">
                    <defs>
                      <linearGradient id="speedGrad" x1="0" x2="0" y1="0" y2="1">
                        <stop offset="0%" stopColor="#00e5ff" stopOpacity="0.3" />
                        <stop offset="100%" stopColor="#00e5ff" stopOpacity="0.0" />
                      </linearGradient>
                    </defs>
                    {(() => {
                      const max = Math.max(20, ...history.map((p) => p.speed)) * 1.15;
                      const points = history.map((p, i) =>
                        `${(i / (history.length - 1)) * 600},${140 - (p.speed / max) * 120}`
                      );
                      const path = points.join(" L ");
                      return (
                        <>
                          <path d={`M ${path} L 600 160 L 0 160 Z`} fill="url(#speedGrad)" />
                          <path d={`M ${path}`} fill="none" stroke="#00e5ff" strokeWidth="2.5" vectorEffect="non-scaling-stroke" />
                        </>
                      );
                    })()}
                  </svg>
                ) : (
                  <div className="empty-sparkline-hint">
                    Start a simulation run to begin rendering live telemetry kinematics.
                  </div>
                )}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* ========================================================= */}
      {/* SECTION 2: DIGITAL TWIN FULLSCREEN */}
      {/* ========================================================= */}
      {activeTab === "digital-twin" && (
        <div className="digital-twin-suite">
          <div className="panel auto-panel full-twin-panel">
            <div className="panel-heading">
              <div className="panel-title-group">
                <CarFront size={18} color="#00e5ff" />
                <h3>EV Digital Twin — Full High-Resolution Stage</h3>
              </div>
              <div className="heading-actions">
                <span className="live-label">{running ? "● 60 FPS INTERACTIVE" : "○ STANDBY"}</span>
              </div>
            </div>

            <div className="vehicle-stage-full">
              <Suspense fallback={<div className="canvas-loader">Initializing High-Definition 3D Canvas...</div>}>
                <Vehicle3D
                  speed={Number(t.speed_kmh) || 0}
                  acceleration={Number(t.acceleration) || 0}
                  roadSlope={Number(controls.road_slope) || 0}
                  brake={Number(controls.brake) || 0}
                  soc={Number(t.battery_soc ?? 90)}
                  motorKw={Number(t.motor_power_kw) || 0}
                  motorTemp={Number(t.motor_temperature) || 25}
                  thermalStatus={ai.overall_status === "CRITICAL" ? "CRITICAL" : (t.thermal_status || "NORMAL")}
                />
              </Suspense>
              <div className="stage-controls-hint">
                <span>Left Click + Drag: Orbit Camera</span>
                <span>Scroll: Zoom In/Out</span>
                <span>Active Dynamics: Suspension Heave, Tire Velocity, Dynamic Braking Glow & Incline Pitch</span>
              </div>
            </div>

            <div className="twin-telemetry-tray">
              <div className="tray-cell"><span>SPEED</span><strong>{number(t.speed_kmh, 1)} km/h</strong></div>
              <div className="tray-cell"><span>THROTTLE</span><strong>{number(controls.acceleration * 100, 0)}%</strong></div>
              <div className="tray-cell"><span>BRAKE</span><strong>{number(controls.brake * 100, 0)}%</strong></div>
              <div className="tray-cell"><span>SLOPE</span><strong>{number(controls.road_slope * 100, 1)}%</strong></div>
              <div className="tray-cell"><span>BATTERY SOC</span><strong>{number(t.battery_soc, 1)}%</strong></div>
              <div className="tray-cell"><span>MOTOR KW</span><strong>{number(t.motor_power_kw, 1)} kW</strong></div>
              <div className="tray-cell"><span>MOTOR TEMP</span><strong>{number(t.motor_temperature, 1)} °C</strong></div>
              <div className="tray-cell"><span>THERMAL</span><strong style={{ color: statusColor }}>{t.thermal_status || "NORMAL"}</strong></div>
            </div>
          </div>
        </div>
      )}

      {/* ========================================================= */}
      {/* SECTION 3: BATTERY & POWERTRAIN */}
      {/* ========================================================= */}
      {activeTab === "powertrain" && (
        <PowertrainIntelligence
          telemetry={t}
          controls={controls}
          number={number}
        />
      )}

      {/* ========================================================= */}
      {/* SECTION 4: AI INTELLIGENCE */}
      {/* ========================================================= */}
      {activeTab === "ai" && (
        <AiIntelligenceView
          telemetry={t}
          aiOnline={aiOnline}
          number={number}
          statusColor={statusColor}
          aiStatusColor={aiStatusColor}
        />
      )}

      {/* ========================================================= */}
      {/* SECTION 5: PERFORMANCE OPTIMIZER */}
      {/* ========================================================= */}
      {activeTab === "optimizer" && (
        <PerformanceOptimizerView
          optimizerResult={optimizerResult}
          drivingProfile={drivingProfile}
          setDrivingProfile={setDrivingProfile}
          currentStyle={currentStyle}
          setCurrentStyle={setCurrentStyle}
          number={number}
        />
      )}

      {/* ========================================================= */}
      {/* SECTION 6: SIMULATION HISTORY */}
      {/* ========================================================= */}
      {activeTab === "history" && (
        <SimulationHistoryView
          sessions={sessions}
          totalSessions={totalSessions}
          selectedSessionId={selectedSessionId}
          selectedSessionDetail={selectedSessionDetail}
          selectSession={selectSession}
          loadHistory={loadHistory}
          historyLoading={historyLoading}
          historyError={historyError}
          historyTab={historyTab}
          setHistoryTab={setHistoryTab}
          sessionTelemetryRecords={sessionTelemetryRecords}
          sessionPredictions={sessionPredictions}
          sessionOptimizerList={sessionOptimizerList}
          sessionDiagEvents={sessionDiagEvents}
          number={number}
        />
      )}

      {/* ========================================================= */}
      {/* SECTION 7: ADVANCED ANALYTICS */}
      {/* ========================================================= */}
      {activeTab === "analytics" && (
        <div className="analytics-wrapper">
          <Suspense fallback={<div className="canvas-loader">Loading Engineering Analytics Studio...</div>}>
            <AnalyticsDashboard availableSessions={sessions} />
          </Suspense>
        </div>
      )}

      {/* ========================================================= */}
      {/* SECTION 8: ENGINEERING REPORTS */}
      {/* ========================================================= */}
      {activeTab === "reports" && (
        <EngineeringReportsView
          sessions={sessions}
          selectedSessionDetail={selectedSessionDetail}
          selectSession={selectSession}
          number={number}
        />
      )}

      {/* Automotive Terminal Footer */}
      <footer className="footer">
        <div className="footer-left">
          <span>EVVERSE DIGITAL TWIN</span>
          <span className="dot">•</span>
          <span>ISO 26262 POWERTRAIN ARCHITECTURE</span>
          <span className="dot">•</span>
          <span>PHASE 8 PREMIUM AUTOMOTIVE UI/UX</span>
        </div>
        <div className="footer-right">
          <span>STORAGE: SQLITE PERSISTENT</span>
          <span className="dot">•</span>
          <span>STATUS: ALL SUBSYSTEMS NOMINAL</span>
        </div>
      </footer>
    </div>
  );
}

export default App;
