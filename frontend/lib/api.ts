import type {
  Alert,
  DashboardSummary,
  DetectionRule,
  Incident,
  IncidentDetail,
  IPAnalysis,
  LogSource,
  Paginated,
  ScenarioInfo,
  ScenarioRunResult,
  SearchResults,
  SecurityEvent,
  TimelinePoint,
  TopSourceIP,
  UserAnalysis,
} from "@/types";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export class ApiError extends Error {
  status: number;
  constructor(status: number, message: string) {
    super(message);
    this.status = status;
  }
}

async function apiFetch<T>(path: string, params?: Record<string, string | number | undefined>): Promise<T> {
  const url = new URL(`${API_BASE_URL}/api${path}`);
  if (params) {
    for (const [key, value] of Object.entries(params)) {
      if (value !== undefined && value !== "") url.searchParams.set(key, String(value));
    }
  }
  const response = await fetch(url.toString(), { cache: "no-store" });
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    throw new ApiError(response.status, body.detail || `Request failed: ${response.status}`);
  }
  return response.json() as Promise<T>;
}

export function getEvents(params: {
  page?: number;
  page_size?: number;
  event_type?: string;
  severity?: string;
  result?: string;
  source_ip?: string;
  username?: string;
  sort?: string;
}) {
  return apiFetch<Paginated<SecurityEvent>>("/events", params);
}

export function getEvent(id: string) {
  return apiFetch<SecurityEvent>(`/events/${encodeURIComponent(id)}`);
}

export function getAlerts(params: { page?: number; page_size?: number; severity?: string; status?: string; source_ip?: string }) {
  return apiFetch<Paginated<Alert>>("/alerts", params);
}

export function getAlert(id: string) {
  return apiFetch<Alert>(`/alerts/${encodeURIComponent(id)}`);
}

export function getIncidents(params: { page?: number; page_size?: number; severity?: string; status?: string }) {
  return apiFetch<Paginated<Incident>>("/incidents", params);
}

export function getIncident(id: string) {
  return apiFetch<IncidentDetail>(`/incidents/${encodeURIComponent(id)}`);
}

export async function updateIncident(id: string, payload: { status?: string; notes?: string }) {
  const response = await fetch(`${API_BASE_URL}/api/incidents/${encodeURIComponent(id)}`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    throw new ApiError(response.status, body.detail || `Request failed: ${response.status}`);
  }
  return response.json() as Promise<Incident>;
}

export function getDetectionRules() {
  return apiFetch<DetectionRule[]>("/detection-rules");
}

export function getDetectionRule(id: string) {
  return apiFetch<DetectionRule>(`/detection-rules/${encodeURIComponent(id)}`);
}

export function getIPAnalysis(ip: string) {
  return apiFetch<IPAnalysis>(`/ip/${encodeURIComponent(ip)}`);
}

export function getUserAnalysis(username: string) {
  return apiFetch<UserAnalysis>(`/users/${encodeURIComponent(username)}`);
}

export function getDashboardSummary() {
  return apiFetch<DashboardSummary>("/dashboard/summary");
}

export function getDashboardTimeline(range: string) {
  return apiFetch<TimelinePoint[]>("/dashboard/timeline", { range });
}

export function getTopSourceIPs(limit = 10) {
  return apiFetch<TopSourceIP[]>("/dashboard/top-ips", { limit });
}

export function getLogSources() {
  return apiFetch<LogSource[]>("/log-sources");
}

export function search(q: string) {
  return apiFetch<SearchResults>("/search", { q });
}

export function getScenarios() {
  return apiFetch<ScenarioInfo[]>("/demo/scenarios");
}

export async function runScenario(scenarioId: string) {
  const response = await fetch(`${API_BASE_URL}/api/demo/scenarios/${encodeURIComponent(scenarioId)}/run`, {
    method: "POST",
  });
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    throw new ApiError(response.status, body.detail || `Request failed: ${response.status}`);
  }
  return response.json() as Promise<ScenarioRunResult>;
}
