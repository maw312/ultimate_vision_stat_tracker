const BASE = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export interface JobStatus {
  job_id: string;
  filename: string;
  status: "queued" | "processing" | "completed" | "failed";
  progress: number;
  error: string | null;
  created_at: string;
  updated_at: string;
}

export interface EventRecord {
  id: number;
  job_id: string;
  event_type: string;
  frame_idx: number;
  track_id: number;
  confidence: number;
  needs_review: boolean;
  reviewed: boolean;
  metadata: { bbox?: number[] };
  correction: Correction | null;
}

export interface Correction {
  action: "confirm" | "correct" | "dismiss";
  corrected_event_type?: string;
  notes?: string;
  reviewed_at?: string;
}

export interface StatsSummary {
  player_touches: Record<string, number>;
  frames_tracked: number;
  events: EventRecord[];
  assignments?: Record<string, string>;
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, init);
  if (!res.ok) {
    const text = await res.text().catch(() => res.statusText);
    throw new Error(`${res.status}: ${text}`);
  }
  return res.json() as Promise<T>;
}

export async function uploadVideo(file: File): Promise<{ job_id: string; status: string }> {
  const form = new FormData();
  form.append("file", file);
  return request("/upload-video", { method: "POST", body: form });
}

export async function getJobStatus(jobId: string): Promise<JobStatus> {
  return request(`/jobs/${jobId}`);
}

export async function getStats(jobId: string): Promise<StatsSummary> {
  return request(`/stats/${jobId}`);
}

export async function getEvents(
  jobId: string,
  flaggedOnly = false
): Promise<EventRecord[]> {
  return request(`/jobs/${jobId}/events${flaggedOnly ? "?flagged_only=true" : ""}`);
}

export async function submitCorrection(
  eventId: number,
  correction: Correction
): Promise<void> {
  await request(`/events/${eventId}/correction`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(correction),
  });
}

export async function recomputeStats(jobId: string): Promise<StatsSummary> {
  return request(`/jobs/${jobId}/recompute-stats`, { method: "POST" });
}

export async function getAssignments(jobId: string): Promise<Record<string, string>> {
  return request(`/jobs/${jobId}/assignments`);
}

export async function saveAssignments(
  jobId: string,
  assignments: Record<string, string>
): Promise<Record<string, string>> {
  return request(`/jobs/${jobId}/assignments`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(assignments),
  });
}

export function frameUrl(jobId: string, frameIdx: number, bbox?: number[]): string {
  const params = bbox
    ? `?x1=${bbox[0]}&y1=${bbox[1]}&x2=${bbox[2]}&y2=${bbox[3]}`
    : "";
  return `${BASE}/jobs/${jobId}/frames/${frameIdx}${params}`;
}
