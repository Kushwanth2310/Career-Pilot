
import React from 'react';

import {
  LayoutDashboard,
  Compass,
  UserRound,
  Bookmark,
  ChartNoAxesCombined,
  Sun,
  Moon,
  Menu,
  X,
  Sparkles,
  LogOut,
  ArrowUpRight,
} from 'lucide-react';

const links = [
  ['dashboard', 'Overview', LayoutDashboard],
  ['explore', 'Discover jobs', Compass],
  ['saved', 'Saved jobs', Bookmark],
  ['profile', 'My profile', UserRound],
  ['analytics', 'Insights', ChartNoAxesCombined],
];

function Brand() {
  return (
    <div className="brand">
      <span className="brand-mark">⌁</span>
      <span>
        career<span className="brand-accent">pilot</span>
        <small>CAREER INTELLIGENCE</small>
      </span>
    </div>
  );
}

export default function Layout({
  active,
  onNavigate,
  dark,
  setDark,
  children,
  candidate,
}) {
  const [open, setOpen] = React.useState(false);

  const navigate = (key) => {
    onNavigate(key);
    setOpen(false);
  };

  const activeLabel =
    links.find((item) => item[0] === active)?.[1] ||
    (active === 'assistant' ? 'Pilot Assistant' : 'Overview');

  return (
    <div className={`app-shell ${dark ? 'dark' : ''}`}>
      <aside className={`sidebar ${open ? 'sidebar-open' : ''}`}>

        {/* BRAND */}
        <div className="sidebar-top">
          <Brand />

          <button
            className="icon-btn mobile-only"
            onClick={() => setOpen(false)}
            aria-label="Close navigation"
          >
            <X size={18} />
          </button>
        </div>

        {/* MAIN NAVIGATION */}
        <div className="workspace-label">WORKSPACE</div>

        <nav>
          {links.map(([key, label, Icon]) => (
            <button
              key={key}
              className={`nav-link ${active === key ? 'active' : ''}`}
              onClick={() => navigate(key)}
            >
              <Icon size={18} />
              <span>{label}</span>

              {key === 'saved' && <span className="nav-dot" />}
            </button>
          ))}
        </nav>

        {/* SIDEBAR BOTTOM */}
        <div className="sidebar-bottom">

          {/* CLICKABLE CAREERPILOT ASSISTANT BANNER */}
          <div
            className="pilot-card"
            role="button"
            tabIndex={0}
            aria-label="Open CareerPilot Assistant"
            onClick={() => navigate('assistant')}
            onKeyDown={(event) => {
              if (event.key === 'Enter' || event.key === ' ') {
                event.preventDefault();
                navigate('assistant');
              }
            }}
          >
            <div className="pilot-orb">
              <Sparkles size={17} />
            </div>

            <div>
              <b>Meet Pilot</b>
              <p>Your personal AI career copilot.</p>
              <span className="pilot-card-action">
                Chat with Pilot <ArrowUpRight size={13} />
              </span>
            </div>
          </div>

          {/* USER INFORMATION */}
          <div className="user-mini">
            <div className="avatar">
              {(candidate?.name || 'U').slice(0, 1).toUpperCase()}
            </div>

            <div className="user-mini-text">
              <b>{candidate?.name || 'Candidate'}</b>
              <span>
                {candidate?.email || 'CareerPilot account'}
              </span>
            </div>

            <LogOut size={16} className="muted" />
          </div>
        </div>
      </aside>

      {/* MOBILE SIDEBAR OVERLAY */}
      {open && (
        <button
          className="mobile-scrim"
          onClick={() => setOpen(false)}
          aria-label="Close navigation"
        />
      )}

      {/* MAIN CONTENT */}
      <main className="main-area">
        <header className="topbar">

          <button
            className="icon-btn mobile-only"
            onClick={() => setOpen(true)}
            aria-label="Open navigation"
          >
            <Menu size={19} />
          </button>

          <div className="breadcrumb">
            Workspace <span>/</span> <b>{activeLabel}</b>
          </div>

          <div className="top-actions">
            <span className="live-status">
              <i /> Backend connected
            </span>

            <button
              className="icon-btn"
              onClick={() => setDark(!dark)}
              title="Toggle theme"
              aria-label="Toggle theme"
            >
              {dark ? <Sun size={18} /> : <Moon size={18} />}
            </button>

            <div className="avatar small">
              {(candidate?.name || 'U').slice(0, 1).toUpperCase()}
            </div>
          </div>
        </header>

        <div className="page-wrap">
          {children}
        </div>
      </main>
    </div>
  );
}
