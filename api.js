const TOKEN_KEY = "rs_token";

export const auth = {
  get token() { try { return localStorage.getItem(TOKEN_KEY) || ""; } catch { return ""; } },
  get role() { try { return localStorage.getItem(TOKEN_KEY + "_role") || ""; } catch { return ""; } },
  set(token, role) { try { localStorage.setItem(TOKEN_KEY, token); localStorage.setItem(TOKEN_KEY + "_role", role); } catch {} },
  clear() { try { localStorage.removeItem(TOKEN_KEY); localStorage.removeItem(TOKEN_KEY + "_role"); } catch {} },
};

async function request(path, options = {}) {
  const headers = { ...(options.headers || {}) };
  if (auth.token) headers.Authorization = `Bearer ${auth.token}`;
  const res = await fetch(path, { ...options, headers });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(typeof data.detail === "string" ? data.detail : "Something went wrong");
  return data;
}

const json = (body) => ({ method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });

export const api = {
  checkText: (text, platform, language) => request("/api/claims/check", json({ text, platform, language })),
  checkImage: (file, platform) => {
    const f = new FormData();
    f.append("file", file);
    f.append("platform", platform);
    return request("/api/claims/check-image", { method: "POST", body: f });
  },
  trending: () => request("/api/claims/trending"),
  stats: () => request("/api/claims/stats"),
  login: (email, password) => request("/api/auth/login", json({ email, password })),
  register: (email, password) => request("/api/auth/register", json({ email, password })),
  queue: () => request("/api/admin/queue"),
  setVerdict: (id, verdict, summary) => request(`/api/admin/claims/${id}/verdict`, json({ verdict, summary })),
};
