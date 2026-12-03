import React, { useState } from "react";
import {
  FileText,
  Download,
  Calendar,
  Clock,
  CheckCircle2,
  AlertTriangle,
  Layers,
  ArrowRight,
  TrendingDown,
  Gauge,
  Zap,
  Activity,
  FileCheck
} from "lucide-react";
import { getSessionPdfReportUrl } from "../../services/api";

export default function EngineeringReportsView({
  sessions = [],
  selectedSessionDetail,
  selectSession,
  number
}) {
  const [downloadingId, setDownloadingId] = useState(null);

  const handleDownload = (sessionId) => {
    setDownloadingId(sessionId);
    const url = getSessionPdfReportUrl(sessionId);
    const link = document.createElement("a");
    link.href = url;
    link.target = "_blank";
    link.download = `EVVERSE_Engineering_Report_Session_${sessionId}.pdf`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    setTimeout(() => setDownloadingId(null), 1200);
  };

  return (
    <div className="reports-suite">
      <div className="section-header-row">
        <div>
          <span className="eyebrow">AUTOMOTIVE COMPLIANCE & EXPORT</span>
          <h2 className="section-title">Automotive Engineering Reports</h2>
          <p className="section-desc">
            Generate and download high-resolution engineering verification reports in vector PDF format, including thermodynamic curves, AI ground truth residuals, and drive-cycle energy balances.
          </p>
        </div>
        <div className="status-chip-group">
          <span className="automotive-chip">REPORTLAB ENGINE READY</span>
          <span className="automotive-chip">STANDARDS: ISO 26262 & WLTP AUDIT</span>
        </div>
      </div>

      <div className="reports-layout-grid">
        {/* Left: Available Sessions List for Report Generation */}
        <div className="panel auto-panel">
          <div className="panel-heading">
            <div className="panel-title-group">
              <FileText size={18} color="#00e5ff" />
              <h3>Simulation Sessions Archive</h3>
            </div>
            <span className="badge-eng">{sessions.length} RUNS</span>
          </div>

          <div className="reports-sessions-list">
            {sessions.length === 0 ? (
              <div className="empty-state-notice">
                No recorded simulation sessions found. Start a simulation run from the Overview to generate engineering session data.
              </div>
            ) : (
              sessions.map((s) => (
                <div
                  key={s.id}
                  className={`report-session-card ${selectedSessionDetail?.id === s.id ? "active" : ""}`}
                  onClick={() => selectSession(s.id)}
                >
                  <div className="report-card-top">
                    <div>
                      <strong className="session-tag">SESSION #{s.id}</strong>
                      <span className="session-date">
                        <Calendar size={12} /> {s.start_time ? new Date(s.start_time).toLocaleDateString() : "--"}
                        <Clock size={12} style={{ marginLeft: "6px" }} /> {s.total_duration_seconds ? `${s.total_duration_seconds}s` : "--"}
                      </span>
                    </div>
                    <button
                      className="btn-download-pdf"
                      onClick={(e) => {
                        e.stopPropagation();
                        handleDownload(s.id);
                      }}
                      disabled={downloadingId === s.id}
                    >
                      <Download size={14} />
                      {downloadingId === s.id ? "Generating..." : "Download PDF"}
                    </button>
                  </div>

                  <div className="report-card-metrics">
                    <span className="metric-chip">{s.driving_profile}</span>
                    <span className="metric-chip">{s.driver_style}</span>
                    <span className="metric-chip">{number(s.total_distance_km, 3)} km</span>
                    <span className="metric-chip">{number(s.total_energy_consumed_kwh, 4)} kWh</span>
                    <span className={`status-pill ${s.status.toLowerCase()}`}>{s.status}</span>
                  </div>
                </div>
              ))
            )}
          </div>
        </div>

        {/* Right: Report Preview & Document Metadata */}
        <div className="panel auto-panel">
          <div className="panel-heading">
            <div className="panel-title-group">
              <FileCheck size={18} color="#38ef7d" />
              <h3>Report Document Preview & Certification</h3>
            </div>
            {selectedSessionDetail && (
              <span className="badge-eng">SESSION #{selectedSessionDetail.id} SELECTED</span>
            )}
          </div>

          {selectedSessionDetail ? (
            <div className="report-preview-sheet">
              <div className="preview-header">
                <div className="preview-brand">
                  <h4>EVVERSE AUTOMOTIVE ENGINEERING</h4>
                  <p>DIGITAL TWIN VERIFICATION & ACCREDITATION SUITE</p>
                </div>
                <div className="preview-meta">
                  <span>UUID: {selectedSessionDetail.session_uuid?.slice(0, 8)}...</span>
                  <span>STATUS: {selectedSessionDetail.status}</span>
                </div>
              </div>

              <div className="preview-divider" />

              <div className="preview-body">
                <h5>Executive Summary: Session #{selectedSessionDetail.id}</h5>
                <p>
                  This document serves as the formal engineering audit record for simulation session #{selectedSessionDetail.id}. The test was conducted under <strong>{selectedSessionDetail.driving_profile}</strong> profile conditions with <strong>{selectedSessionDetail.driver_style}</strong> throttle characteristics.
                </p>

                <div className="preview-table-grid">
                  <div className="preview-kpi">
                    <span>TOTAL DURATION</span>
                    <strong>{number(selectedSessionDetail.total_duration_seconds)} s</strong>
                  </div>
                  <div className="preview-kpi">
                    <span>DISTANCE TRAVELED</span>
                    <strong>{number(selectedSessionDetail.total_distance_km, 3)} km</strong>
                  </div>
                  <div className="preview-kpi">
                    <span>AVERAGE ROAD VELOCITY</span>
                    <strong>{number(selectedSessionDetail.average_speed_kmh)} km/h</strong>
                  </div>
                  <div className="preview-kpi">
                    <span>PEAK ROAD VELOCITY</span>
                    <strong>{number(selectedSessionDetail.maximum_speed_kmh)} km/h</strong>
                  </div>
                  <div className="preview-kpi">
                    <span>BATTERY SOC DELTA</span>
                    <strong>{number(selectedSessionDetail.starting_soc, 0)}% → {number(selectedSessionDetail.ending_soc ?? selectedSessionDetail.starting_soc, 0)}%</strong>
                  </div>
                  <div className="preview-kpi">
                    <span>NET ENERGY CONSUMPTION</span>
                    <strong>{number(selectedSessionDetail.total_energy_consumed_kwh, 4)} kWh</strong>
                  </div>
                </div>

                <div className="preview-features-list">
                  <h6>Included In Comprehensive Report:</h6>
                  <ul>
                    <li>✓ High-frequency kinematic profiles (v(t), a(t), road gradient)</li>
                    <li>✓ DC terminal voltage vs OCV state-of-charge discharge trajectory</li>
                    <li>✓ Motor shaft mechanical output (P_mech &le; 150 kW) vs battery electrical draw</li>
                    <li>✓ Liquid cooling loop thermal delta (pack core and winding stator temperatures)</li>
                    <li>✓ Supervised AI anomaly classifier confidence scores and diagnostic fault tree</li>
                  </ul>
                </div>

                <div className="preview-action-row">
                  <button
                    className="btn btn-primary-automotive"
                    onClick={() => handleDownload(selectedSessionDetail.id)}
                    disabled={downloadingId === selectedSessionDetail.id}
                  >
                    <Download size={16} />
                    {downloadingId === selectedSessionDetail.id ? "Compiling PDF..." : `Export Official PDF Report (Session #${selectedSessionDetail.id})`}
                  </button>
                </div>
              </div>
            </div>
          ) : (
            <div className="empty-state-notice" style={{ padding: "60px 20px" }}>
              <FileText size={40} color="#253545" style={{ marginBottom: "12px" }} />
              <p>Select any recorded session from the left column to preview document contents and download the formal engineering audit report.</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
