/** Typed REST API client configured via VITE_API_BASE_URL (no hardcoded localhost in prod). */

export const API_BASE_URL: string =
  import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

function authHeaders(): Record<string, string> {
  const token = localStorage.getItem('lhsa_farm_token');
  const headers: Record<string, string> = { 'Content-Type': 'application/json' };
  if (token) headers['X-Farm-Token'] = token;
  return headers;
}

async function apiRequest<T>(path: string, init?: RequestInit): Promise<T> {
  const resp = await fetch(`${API_BASE_URL}${path}`, {
    ...init,
    headers: { ...authHeaders(), ...(init?.headers || {}) },
  });
  if (!resp.ok) {
    const msg = await resp.text().catch(() => resp.statusText);
    throw new Error(`API ${resp.status}: ${msg}`);
  }
  return (await resp.json()) as T;
}

export const api = {
  health: () => apiRequest<{ status: string; version: string }>('/health'),
  getWeather: (lat: number, lon: number, location: string, species: string) =>
    apiRequest<any>(
      `/api/v1/weather?lat=${lat}&lon=${lon}&location=${encodeURIComponent(location)}&species=${species}`
    ),
  computeAdvisory: (body: Record<string, unknown>) =>
    apiRequest<any>('/api/v1/advisory', { method: 'POST', body: JSON.stringify(body) }),
  computeEconomics: (body: Record<string, unknown>) =>
    apiRequest<any>('/api/v1/economics', { method: 'POST', body: JSON.stringify(body) }),
  getEvidence: () => apiRequest<any>('/api/v1/evidence'),
  createFarm: (body: { name: string; location_label: string; lat: number; lon: number }) =>
    apiRequest<any>('/api/v1/farms', { method: 'POST', body: JSON.stringify(body) }),
  getCurrentFarm: () => apiRequest<any>('/api/v1/farms/current'),
  listAnimals: () => apiRequest<any[]>('/api/v1/herd/animals'),
  createAnimal: (body: Record<string, unknown>) =>
    apiRequest<any>('/api/v1/herd/animals', { method: 'POST', body: JSON.stringify(body) }),
  listObservations: () => apiRequest<any[]>('/api/v1/observations'),
  saveObservation: (body: Record<string, unknown>) =>
    apiRequest<any>('/api/v1/observations', { method: 'POST', body: JSON.stringify(body) }),
  getAlerts: (species: string) => apiRequest<any[]>(`/api/v1/alerts?species=${species}`),
  ackAlert: (id: number) =>
    apiRequest<any>(`/api/v1/alerts/${id}/ack`, { method: 'POST' }),
  listMarketplace: (params: URLSearchParams) =>
    apiRequest<any[]>(`/api/v1/marketplace?${params.toString()}`),
  createListing: (body: Record<string, unknown>) =>
    apiRequest<any>('/api/v1/marketplace', { method: 'POST', body: JSON.stringify(body) }),
  reportListing: (id: string) =>
    apiRequest<any>(`/api/v1/marketplace/${encodeURIComponent(id)}/report`, { method: 'POST' }),
  getShareSummaries: (risk: string, thi: number, lang: string) =>
    apiRequest<{ whatsapp: string; sms: string }>(
      `/api/v1/reports/share?risk_level=${risk}&thi=${thi}&lang=${lang}`
    ),
  askAi: (body: Record<string, unknown>) =>
    apiRequest<{ answer: string; mode: string; disclaimer: string }>('/api/v1/ai/ask', {
      method: 'POST',
      body: JSON.stringify(body),
    }),
};
