const API_BASE = "http://127.0.0.1:8000";

export async function getHealth() {
  const response = await fetch(`${API_BASE}/api/health`);
  if (!response.ok) throw new Error("Backend unavailable");
  return response.json();
}

export async function getStatus() {
  const response = await fetch(`${API_BASE}/api/simulation/status`);
  if (!response.ok) throw new Error("Could not fetch simulation status");
  return response.json();
}

export async function startSimulation() {
  const response = await fetch(`${API_BASE}/api/simulation/start`, {
    method: "POST",
  });
  if (!response.ok) throw new Error("Could not start simulation");
  return response.json();
}

export async function stopSimulation() {
  const response = await fetch(`${API_BASE}/api/simulation/stop`, {
    method: "POST",
  });
  if (!response.ok) throw new Error("Could not stop simulation");
  return response.json();
}

export async function resetSimulation() {
  const response = await fetch(`${API_BASE}/api/simulation/reset`, {
    method: "POST",
  });
  if (!response.ok) throw new Error("Could not reset simulation");
  return response.json();
}

export async function updateControls(controls) {
  const response = await fetch(`${API_BASE}/api/simulation/controls`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(controls),
  });
  if (!response.ok) throw new Error("Could not update driving controls");
  return response.json();
}

export async function predictScenario(params) {
  const response = await fetch(`${API_BASE}/api/ai/predict`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(params),
  });
  if (!response.ok) throw new Error("Failed to get AI scenario prediction");
  return response.json();
}

export async function getAiDiagnostics() {
  const response = await fetch(`${API_BASE}/api/ai/diagnostics`);
  if (!response.ok) throw new Error("Could not fetch AI diagnostics");
  return response.json();
}

export async function optimizeDrivingStrategy(params) {
  const response = await fetch(`${API_BASE}/api/ai/optimize`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(params),
  });
  if (!response.ok) throw new Error("Failed to optimize driving strategy");
  return response.json();
}

// Phase 5: Simulation History API
export async function getHistorySessions(limit = 20, offset = 0) {
  const response = await fetch(`${API_BASE}/api/history/sessions?limit=${limit}&offset=${offset}`);
  if (!response.ok) throw new Error("Could not fetch simulation sessions");
  return response.json();
}

export async function getSessionSummary(sessionId) {
  const response = await fetch(`${API_BASE}/api/history/sessions/${sessionId}`);
  if (!response.ok) throw new Error(`Could not fetch session #${sessionId}`);
  return response.json();
}

export async function getSessionTelemetry(sessionId, limit = 50, offset = 0) {
  const response = await fetch(`${API_BASE}/api/history/sessions/${sessionId}/telemetry?limit=${limit}&offset=${offset}`);
  if (!response.ok) throw new Error(`Could not fetch telemetry for session #${sessionId}`);
  return response.json();
}

export async function getSessionPredictions(sessionId) {
  const response = await fetch(`${API_BASE}/api/history/sessions/${sessionId}/predictions`);
  if (!response.ok) throw new Error(`Could not fetch predictions for session #${sessionId}`);
  return response.json();
}

export async function getSessionOptimizer(sessionId) {
  const response = await fetch(`${API_BASE}/api/history/sessions/${sessionId}/optimizer`);
  if (!response.ok) throw new Error(`Could not fetch optimizer records for session #${sessionId}`);
  return response.json();
}

export async function getSessionDiagnostics(sessionId) {
  const response = await fetch(`${API_BASE}/api/history/sessions/${sessionId}/diagnostics`);
  if (!response.ok) throw new Error(`Could not fetch diagnostics for session #${sessionId}`);
  return response.json();
}

export async function getDatabaseStats() {
  const response = await fetch(`${API_BASE}/api/database/stats`);
  if (!response.ok) throw new Error("Could not fetch database stats");
  return response.json();
}

// Phase 6: Advanced Analytics & Reports API
export async function getAnalyticsOverview() {
  const response = await fetch(`${API_BASE}/api/analytics/overview`);
  if (!response.ok) throw new Error("Could not fetch analytics overview");
  return response.json();
}

export async function getSessionAnalytics(sessionId) {
  const response = await fetch(`${API_BASE}/api/analytics/sessions/${sessionId}`);
  if (!response.ok) throw new Error(`Could not fetch analytics for session #${sessionId}`);
  return response.json();
}

export async function compareSessions(sessionIds) {
  const response = await fetch(`${API_BASE}/api/analytics/compare`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ session_ids: sessionIds }),
  });
  if (!response.ok) {
    const err = await response.json().catch(() => ({}));
    throw new Error(err.detail || "Could not compare sessions");
  }
  return response.json();
}

export async function getEnergyTrends(sessionId = null) {
  const url = sessionId ? `${API_BASE}/api/analytics/energy-trends?session_id=${sessionId}` : `${API_BASE}/api/analytics/energy-trends`;
  const response = await fetch(url);
  if (!response.ok) throw new Error("Could not fetch energy trends");
  return response.json();
}

export async function getThermalAnalysis(sessionId) {
  const response = await fetch(`${API_BASE}/api/analytics/thermal-analysis/${sessionId}`);
  if (!response.ok) throw new Error(`Could not fetch thermal analysis for session #${sessionId}`);
  return response.json();
}

export async function getAiEvaluation(sessionId) {
  const response = await fetch(`${API_BASE}/api/analytics/ai-evaluation/${sessionId}`);
  if (!response.ok) throw new Error(`Could not fetch AI evaluation for session #${sessionId}`);
  return response.json();
}

export function getSessionPdfReportUrl(sessionId) {
  return `${API_BASE}/api/reports/sessions/${sessionId}/pdf`;
}

export const WS_URL = "ws://127.0.0.1:8000/ws/telemetry";
