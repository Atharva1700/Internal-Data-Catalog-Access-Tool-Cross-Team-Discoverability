const BASE = "/api";

// In a real deployment this would come from your auth/session layer.
const CURRENT_USER = "you@company.com";

async function request(path, options = {}) {
  const res = await fetch(`${BASE}${path}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      "X-User-Email": CURRENT_USER,
      ...(options.headers || {}),
    },
  });
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body.error || `Request failed: ${res.status}`);
  }
  return res.json();
}

export const api = {
  searchDatasets: (q, owner) => {
    const params = new URLSearchParams();
    if (q) params.set("q", q);
    if (owner) params.set("owner", owner);
    return request(`/datasets?${params.toString()}`);
  },
  getDataset: (name) => request(`/datasets/${encodeURIComponent(name)}`),
  createDataset: (payload) =>
    request(`/datasets`, { method: "POST", body: JSON.stringify(payload) }),
  runQuery: (datasetName, spec) =>
    request(`/query/${encodeURIComponent(datasetName)}`, {
      method: "POST",
      body: JSON.stringify(spec),
    }),
  getAccessLog: (params = {}) => {
    const qs = new URLSearchParams(params);
    return request(`/access-log?${qs.toString()}`);
  },
};
