// Client HTTP de l'API M-ALPR. Le jeton reste en sessionStorage (effacé à la fermeture de l'onglet)
// et n'est jamais placé dans une URL.
const TOKEN_KEY = "malpr_token";
const BASE = "/api/v1";

export const getToken = () => sessionStorage.getItem(TOKEN_KEY);
export const setToken = (token) =>
  token ? sessionStorage.setItem(TOKEN_KEY, token) : sessionStorage.removeItem(TOKEN_KEY);

export class ApiError extends Error {
  constructor(status, message) {
    super(message);
    this.status = status;
  }
}

let onUnauthorized = () => {};
export const setUnauthorizedHandler = (handler) => {
  onUnauthorized = handler;
};

async function request(path, { method = "GET", body, headers = {}, raw = false } = {}) {
  const token = getToken();
  const response = await fetch(`${BASE}${path}`, {
    method,
    body,
    headers: { ...(token ? { Authorization: `Bearer ${token}` } : {}), ...headers },
  });
  if (response.status === 401 && path !== "/auth/token") {
    onUnauthorized();
  }
  if (!response.ok) {
    let message = `Erreur ${response.status}`;
    try {
      const payload = await response.json();
      if (typeof payload.detail === "string") message = payload.detail;
    } catch {
      /* réponse non JSON */
    }
    throw new ApiError(response.status, message);
  }
  return raw ? response : response.json();
}

export const api = {
  login: (username, password) =>
    request("/auth/token", {
      method: "POST",
      body: new URLSearchParams({ username, password }),
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
    }),
  me: () => request("/auth/me"),
  detectImage: (file) => {
    const form = new FormData();
    form.append("upload", file);
    return request("/detection/image", { method: "POST", body: form });
  },
  submitVideo: (file) => {
    const form = new FormData();
    form.append("upload", file);
    return request("/detection/video", { method: "POST", body: form });
  },
  detection: (id) => request(`/detection/${id}`),
  history: (limit = 20, offset = 0) => request(`/history?limit=${limit}&offset=${offset}`),
  search: (query, limit = 50) =>
    request(`/history/search?query=${encodeURIComponent(query)}&limit=${limit}`),
  analytics: () => request("/analytics/overview"),
  // Renvoie une URL blob locale ; à libérer avec URL.revokeObjectURL.
  mediaBlobUrl: async (path) => {
    const response = await request(path, { raw: true });
    return URL.createObjectURL(await response.blob());
  },
};
