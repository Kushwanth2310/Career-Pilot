
const API_BASE = '/api';

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, options);

  const raw = await response.text();

  let parsed;

  try {
    parsed = raw ? JSON.parse(raw) : null;
  } catch {
    parsed = raw;
  }

  if (!response.ok) {
    const detail =
      parsed && typeof parsed === 'object'
        ? parsed.detail || parsed.message
        : parsed;

    throw new Error(
      detail || `Request failed (${response.status})`
    );
  }

  return parsed;
}

const json = (method, body) => ({
  method,
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify(body),
});

export const api = {
  health: () => request('/health'),

  candidates: () => request('/candidates/'),

  candidate: (id) => request(`/candidates/${id}`),

  profile: (id) =>
    request(`/candidates/${id}/profile`),

  resumes: (id) =>
    request(`/candidates/${id}/resumes`),

  uploadResume: (id, file) => {
    const form = new FormData();
    form.append('file', file);

    return request(`/resumes/upload/${id}`, {
      method: 'POST',
      body: form,
    });
  },

  jobs: (params = {}) =>
    request(`/jobs/?${new URLSearchParams(params)}`),

  searchJobs: (params = {}) =>
    request(`/jobs/search?${new URLSearchParams(params)}`),

  job: (id) =>
    request(`/jobs/${id}`),

  recommendations: (id, topK = 20) =>
    request(`/recommendations/${id}?top_k=${topK}`),

  preferences: (id) =>
    request(`/candidates/${id}/preferences`),

  savePreferences: (id, body) =>
    request(
      `/candidates/${id}/preferences`,
      json('PUT', body)
    ),

  createPreferences: (id, body) =>
    request(
      `/candidates/${id}/preferences`,
      json('POST', body)
    ),

  chat: (id, message) =>
    request(
      `/assistant/${id}/chat`,
      json('POST', { message })
    ),
};

export const pick = (...values) =>
  values.find(
    (value) =>
      value !== undefined &&
      value !== null &&
      value !== ''
  );

export const asArray = (value) =>
  Array.isArray(value) ? value : [];

export const titleCase = (value) =>
  String(value || '')
    .replace(/[_-]/g, ' ')
    .replace(/\b\w/g, (character) =>
      character.toUpperCase()
    );
