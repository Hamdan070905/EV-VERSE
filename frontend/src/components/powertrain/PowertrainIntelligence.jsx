import React from "react";
import {
  Battery,
  Zap,
  Gauge,
  Thermometer,
  ShieldCheck,
  ShieldAlert,
  AlertTriangle,
  ArrowDownRight,
  TrendingDown,
  Cpu,
  Layers,
  Activity
} from "lucide-react";
import MetricCard from "../dashboard/MetricCard";

export default function PowertrainIntelligence({ telemetry, controls, number }) {
  const t = telemetry || {};
  const ai = t.ai || {};

  // Motor mechanical power limit is 150 kW
  const motorKw = Number(t.motor_power_kw) || 0;
  // Battery electrical power is motorKw / efficiency (0.93)
  const batteryKw = Number(t.battery_power_kw) || (motorKw > 0 ? motorKw / 0.93 : 0);
  const motorRpm = Number(t.motor_rpm) || 0;
  const regenKw = Number(t.regenerative_power_kw) || (batteryKw < 0 ? Math.abs(batteryKw) : 0);
  const totalRegenKwh = Number(t.regenerative_energy_kwh) || 0;
  const chemicalEnergyKwh = totalRegenKwh * 0.967; // chemical energy accounting within I²R heat losses

  const statusColor =
    t.thermal_status === "CRITICAL" ? "#ff3366" :
    t.thermal_status === "WARNING" ? "#ffb300" : "#00e5ff";

  const aiStatusColor =
    ai.overall_status === "CRITICAL" ? "#ff3366" :
    ai.overall_status === "WARNING" ? "#ffb300" : "#00e5ff";

  return (
    <div className="powertrain-suite">
      <div className="section-header-row">
        <div>
          <span className="eyebrow">HIGH VOLTAGE POWERTRAIN & THERMODYNAMICS</span>
          <h2 className="section-title">Battery & Electric Powertrain Architecture</h2>
          <p className="section-desc">
            Deep telemetry inspection distinguishing motor shaft mechanical output (P_mech &le; 150.0 kW) from battery DC bus electrical power (P_elec &le; 161.3 kW), inverter switching losses, and internal cell Joule heating.
          </p>
        </div>
        <div className="status-chip-group">
          <span className="automotive-chip">PACK: 75.0 kWh Li-Ion NMC</span>
          <span className="automotive-chip">INVERTER EFFICIENCY: 93.0%</span>
        </div>
      </div>

      {/* Grid of Key Powertrain Metrics */}
      <div className="powertrain-metrics-grid">
        <MetricCard
          title="BATTERY VOLTAGE"
          value={number(t.battery_voltage, 1)}
          unit="V"
          icon={Battery}
          color="#00e5ff"
          subtitle="Nominal pack: 400V (320V - 420V)"
        />
        <MetricCard
          title="BATTERY CURRENT"
          value={number(t.battery_current, 1)}
          unit="A"
          icon={Zap}
          color="#38ef7d"
          subtitle={Number(t.battery_current) < 0 ? "Regenerative Charging" : "Discharge Demand"}
        />
        <MetricCard
          title="BATTERY ELECTRICAL POWER"
          value={number(batteryKw, 1)}
          unit="kW"
          icon={Activity}
          color="#ffb300"
          subtitle="DC Bus Terminal Power (P_bat = V*I)"
        />
        <MetricCard
          title="MOTOR MECHANICAL POWER"
          value={number(motorKw, 1)}
          unit="kW"
          icon={Gauge}
          color="#00e5ff"
          subtitle="Shaft Output (Strict Cap: 150.0 kW)"
        />
      </div>

      {/* Powertrain In-Depth Architecture Panels */}
      <div className="powertrain-split-grid">
        {/* Left: Energy Distinction & Regenerative Accounting */}
        <div className="panel auto-panel">
          <div className="panel-heading">
            <div className="panel-title-group">
              <Zap size={18} color="#00e5ff" />
              <h3>Energy Accounting & Power Conversion</h3>
            </div>
            <span className="badge-eng">PHYSICS CONSERVATION</span>
          </div>

          <div className="accounting-table-container">
            <div className="power-flow-diagram">
              <div className="flow-step">
                <span className="flow-label">BATTERY DC BUS</span>
                <strong className="flow-val">{number(batteryKw, 2)} kW</strong>
                <small className="flow-note">Electrical Power</small>
              </div>
              <div className="flow-arrow">
                <span>η = 93%</span>
                <ArrowDownRight size={16} />
              </div>
              <div className="flow-step">
                <span className="flow-label">INVERTER / MOTOR</span>
                <strong className="flow-val">{number(motorKw, 2)} kW</strong>
                <small className="flow-note">Shaft Mechanical Power</small>
              </div>
            </div>

            <div className="accounting-rows">
              <div className="acc-row">
                <span>Motor Mechanical Output (P_mech)</span>
                <strong>{number(motorKw, 2)} kW <small>(Max 150.0 kW)</small></strong>
              </div>
              <div className="acc-row">
                <span>Inverter Electrical Loss (I&sup2;R + Switching)</span>
                <strong>{number(Math.max(0, batteryKw - motorKw), 2)} kW</strong>
              </div>
              <div className="acc-row highlight-cyan">
                <span>Terminal Regenerative Energy Delivered</span>
                <strong>{number(totalRegenKwh, 4)} kWh</strong>
              </div>
              <div className="acc-row highlight-green">
                <span>Stored Chemical Energy (&Delta;E_chem)</span>
                <strong>{number(chemicalEnergyKwh, 4)} kWh <small>(96.7% cell charging eff)</small></strong>
              </div>
              <div className="acc-row">
                <span>Battery State of Health (SOH)</span>
                <strong style={{ color: "#38ef7d" }}>
                  {number(t.battery_soh, 4)}% <small className="soh-badge">SEI GROWTH MODEL</small>
                </strong>
              </div>
              <div className="acc-row">
                <span>Motor Shaft Velocity</span>
                <strong>{number(motorRpm, 0)} RPM</strong>
              </div>
            </div>
          </div>
        </div>

        {/* Right: Thermal Management System & Cell Temperatures */}
        <div className="panel auto-panel">
          <div className="panel-heading">
            <div className="panel-title-group">
              <Thermometer size={18} color={statusColor} />
              <h3>Powertrain Thermal Dynamics</h3>
            </div>
            <span className={`status-pill ${t.thermal_status ? t.thermal_status.toLowerCase() : "normal"}`}>
              {t.thermal_status || "NORMAL"}
            </span>
          </div>

          <div className="thermal-gauges-container">
            <div className="thermal-meter-box">
              <div className="meter-header">
                <span>BATTERY PACK TEMPERATURE</span>
                <strong style={{ color: Number(t.battery_temperature) > 45 ? "#ff3366" : "#00e5ff" }}>
                  {number(t.battery_temperature, 1)} °C
                </strong>
              </div>
              <div className="progress-bar-bg">
                <div
                  className="progress-bar-fill"
                  style={{
                    width: `${Math.min(100, Math.max(0, ((Number(t.battery_temperature) || 25) / 70) * 100))}%`,
                    backgroundColor: Number(t.battery_temperature) > 45 ? "#ff3366" : "#00e5ff"
                  }}
                />
              </div>
              <div className="meter-limits">
                <span>Nominal: 20°C - 35°C</span>
                <span>Max Safety: 60°C</span>
              </div>
            </div>

            <div className="thermal-meter-box" style={{ marginTop: "18px" }}>
              <div className="meter-header">
                <span>TRACTION MOTOR TEMPERATURE</span>
                <strong style={{ color: Number(t.motor_temperature) > 85 ? "#ff3366" : "#ffb300" }}>
                  {number(t.motor_temperature, 1)} °C
                </strong>
              </div>
              <div className="progress-bar-bg">
                <div
                  className="progress-bar-fill"
                  style={{
                    width: `${Math.min(100, Math.max(0, ((Number(t.motor_temperature) || 25) / 120) * 100))}%`,
                    backgroundColor: Number(t.motor_temperature) > 85 ? "#ff3366" : "#ffb300"
                  }}
                />
              </div>
              <div className="meter-limits">
                <span>Nominal: 25°C - 75°C</span>
                <span>Thermal Throttling: 110°C</span>
              </div>
            </div>

            <div className="thermal-diagnostic-callout" style={{ borderColor: statusColor }}>
              <Cpu size={16} color={statusColor} />
              <div>
                <strong>Liquid Cooling Circuit Loop Active</strong>
                <p>
                  Active heat dissipation balancing battery thermal core and stator winding temperature. Radiator flow rates dynamically modulated by BMS safety algorithms.
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
