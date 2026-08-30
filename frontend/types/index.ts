export type Severity = "INFORMATIONAL" | "LOW" | "MEDIUM" | "HIGH" | "CRITICAL";
export type EventResult = "SUCCESS" | "FAILURE" | "UNKNOWN";
export type IncidentStatus = "OPEN" | "INVESTIGATING" | "CONTAINED" | "RESOLVED" | "FALSE_POSITIVE";

export interface Paginated<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
}

export interface SecurityEvent {
  id: string;
  timestamp: string;
  event_type: string;
  source: string;
  source_ip: string | null;
  destination_ip: string | null;
  source_port: number | null;
  destination_port: number | null;
  username: string | null;
  action: string | null;
  result: EventResult;
  severity: Severity;
  message: string | null;
  raw_log: string | null;
  metadata: Record<string, unknown> | null;
  created_at: string;
}

export interface Alert {
  id: string;
  timestamp: string;
  rule_id: string | null;
  severity: Severity;
  title: string;
  description: string | null;
  source_ip: string | null;
  username: string | null;
  risk_score: number;
  status: string;
  evidence: Record<string, unknown> | null;
  incident_id: string | null;
  created_at: string;
}

export interface Incident {
  id: string;
  created_at: string;
  updated_at: string;
  title: string;
  description: string | null;
  severity: Severity;
  status: IncidentStatus;
  source_ip: string | null;
  username: string | null;
  risk_score: number;
  notes: string | null;
}

export interface IncidentDetail extends Incident {
  events: SecurityEvent[];
  rule_ids: string[];
}

export interface DetectionRule {
  id: string;
  name: string;
  description: string | null;
  threshold: string | null;
  severity: Severity;
  enabled: boolean;
  created_at: string;
  updated_at: string;
}

export interface LogSource {
  id: string;
  name: string;
  type: string;
  status: "ONLINE" | "OFFLINE" | "DEGRADED";
  events_received: number;
  last_event: string | null;
}

export interface IPAnalysis {
  ip: string;
  total_events: number;
  failed_logins: number;
  successful_logins: number;
  alerts: number;
  risk_score: number;
  usernames: string[];
  sources: string[];
  incidents: Incident[];
  recent_events: SecurityEvent[];
}

export interface UserAnalysis {
  username: string;
  successful_logins: number;
  failed_logins: number;
  alerts: number;
  last_activity: string | null;
  source_ips: string[];
  incidents: Incident[];
  recent_events: SecurityEvent[];
}

export interface DashboardSummary {
  events_today: number;
  alerts: number;
  open_incidents: number;
  high_severity_alerts: number;
  critical_severity_alerts: number;
  severity_distribution: Record<Severity, number>;
}

export interface TimelinePoint {
  timestamp: string;
  count: number;
}

export interface TopSourceIP {
  source_ip: string;
  event_count: number;
  failed_logins: number;
  alerts: number;
  risk_score: number;
}

export interface SearchResults {
  query: string;
  events: SecurityEvent[];
  alerts: Alert[];
  incidents: Incident[];
}

export interface ScenarioInfo {
  id: string;
  title: string;
  description: string;
  rule_id: string;
}

export interface ScenarioRunResult {
  scenario_id: string;
  events_created: number;
  alerts: Alert[];
}
