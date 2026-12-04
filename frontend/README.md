# CareerPilot Frontend

React + Vite frontend for the existing CareerPilot FastAPI backend. The UI follows the previously supplied CareerPilot reference: warm porcelain/terracotta palette, compact navigation, rounded cards, career intelligence dashboard and Pilot assistant motif. The reference's fictional sample candidate/jobs/analytics were intentionally not carried over as live data.

## Setup

```powershell
cd frontend
npm install
npm run dev
```

Open http://localhost:5173. Vite proxies `/api/*` to `http://127.0.0.1:8000/*`; keep the backend running.

## Files

- `src/App.jsx`: app shell, backend loading, candidate selection, saved-role state, job details modal.
- `src/api/client.js`: API wrapper for candidate, profile, resume, jobs, recommendations, preferences and assistant routes.
- `src/components/Layout.jsx`: sidebar, header, navigation, theme toggle.
- `src/components/UI.jsx`: reusable headings, stats, job cards, notices and empty states.
- `src/pages/`: Dashboard, Explore, Profile, Saved, Analytics and Assistant pages.
- `src/App.css`, `src/index.css`: CareerPilot visual system.

## Backend assumptions

The frontend uses the routes confirmed in the existing backend: `/health`, `/candidates/`, `/candidates/{id}/profile`, `/candidates/{id}/resumes`, `/resumes/upload/{id}`, `/jobs/`, `/jobs/search`, `/recommendations/{id}`, `/candidates/{id}/preferences`, and `/assistant/{id}/chat`.

The first candidate returned by `GET /candidates/` is used as the active candidate. Saved jobs are browser-local (localStorage), because no saved-jobs persistence endpoint was confirmed. Analytics are calculated only from returned recommendation data; no synthetic chart data is shown.

If your backend uses a different response property name for a field, update the defensive `pick(...)` mapping in the corresponding page. Resume upload expects a PDF file and sends multipart field `file`.
