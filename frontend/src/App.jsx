
import React from 'react';
import './App.css';

import Layout from './components/Layout';
import FloatingAssistant from './components/FloatingAssistant';
import { Notice } from './components/UI';

import Dashboard from './pages/Dashboard';
import Explore from './pages/Explore';
import Profile from './pages/Profile';
import Saved from './pages/Saved';
import Analytics from './pages/Analytics';
import Assistant from './pages/Assistant';

import { api, asArray, pick } from './api/client';

import {
  X,
  MapPin,
  BriefcaseBusiness,
  Sparkles,
  CheckCircle2,
  AlertCircle,
} from 'lucide-react';

export default function App() {
  // APPLICATION STATE
  const [active, setActive] = React.useState('dashboard');
  const [dark, setDark] = React.useState(false);

  // CANDIDATE DATA
  const [candidate, setCandidate] = React.useState(null);
  const [profile, setProfile] = React.useState(null);
  const [resumes, setResumes] = React.useState([]);

  // JOB DATA
  const [jobs, setJobs] = React.useState([]);
  const [recommendations, setRecommendations] = React.useState({
    recommendations: [],
  });

  // PREFERENCES
  const [preferences, setPreferences] = React.useState(null);

  // LOADING STATES
  const [loading, setLoading] = React.useState(true);
  const [busy, setBusy] = React.useState(false);

  // APPLICATION FEEDBACK
  const [error, setError] = React.useState('');
  const [toast, setToast] = React.useState('');

  // SELECTED JOB
  const [selectedJob, setSelectedJob] = React.useState(null);

  // SAVED JOBS
  const [savedIds, setSavedIds] = React.useState(() => {
    try {
      return JSON.parse(
        localStorage.getItem('careerpilot.saved') || '[]'
      ).map(String);
    } catch {
      return [];
    }
  });

  const candidateId =
    candidate?.id ?? candidate?.candidate_id ?? null;

  // NOTIFICATIONS
  const notify = (message) => {
    setToast(message);

    window.setTimeout(() => {
      setToast('');
    }, 3500);
  };

  // LOAD ALL BACKEND DATA
  const loadCore = async () => {
    setLoading(true);
    setError('');

    try {
      const candidates = await api.candidates();

      const list = asArray(
        candidates?.candidates || candidates
      );

      const activeCandidate = list[0] || null;

      setCandidate(activeCandidate);

      if (!activeCandidate) {
        setProfile(null);
        setResumes([]);
        setRecommendations({ recommendations: [] });
        setJobs([]);
        setPreferences(null);
        return;
      }

      const id =
        activeCandidate.id ?? activeCandidate.candidate_id;

      const results = await Promise.allSettled([
        api.profile(id),
        api.resumes(id),
        api.recommendations(id, 20),
        api.jobs({ limit: 50, offset: 0 }),
        api.preferences(id),
      ]);

      if (results[0].status === 'fulfilled') {
        setProfile(results[0].value);
      } else {
        setProfile(activeCandidate);
      }

      if (results[1].status === 'fulfilled') {
        setResumes(
          asArray(
            results[1].value?.resumes || results[1].value
          )
        );
      }

      if (results[2].status === 'fulfilled') {
        setRecommendations(
          results[2].value || { recommendations: [] }
        );
      } else {
        setRecommendations({ recommendations: [] });
      }

      if (results[3].status === 'fulfilled') {
        setJobs(
          asArray(
            results[3].value?.jobs || results[3].value
          )
        );
      }

      if (results[4].status === 'fulfilled') {
        setPreferences(results[4].value);
      } else {
        setPreferences(null);
      }

      const failed = results.filter(
        (result) => result.status === 'rejected'
      );

      if (failed.length) {
        console.warn(
          'Some CareerPilot endpoints did not load:',
          failed.map((result) => result.reason)
        );
      }
    } catch (err) {
      setError(
        err.message || 'Could not connect to CareerPilot backend.'
      );
    } finally {
      setLoading(false);
    }
  };

  // INITIAL BACKEND CONNECTION
  React.useEffect(() => {
    let cancelled = false;

    const initialize = async () => {
      try {
        const candidates = await api.candidates();

        if (cancelled) return;

        const list = asArray(
          candidates?.candidates || candidates
        );

        const activeCandidate = list[0] || null;

        setCandidate(activeCandidate);

        if (!activeCandidate) {
          setProfile(null);
          setResumes([]);
          setRecommendations({ recommendations: [] });
          setJobs([]);
          setPreferences(null);
          return;
        }

        const id =
          activeCandidate.id ?? activeCandidate.candidate_id;

        const results = await Promise.allSettled([
          api.profile(id),
          api.resumes(id),
          api.recommendations(id, 20),
          api.jobs({ limit: 50, offset: 0 }),
          api.preferences(id),
        ]);

        if (cancelled) return;

        if (results[0].status === 'fulfilled') {
          setProfile(results[0].value);
        } else {
          setProfile(activeCandidate);
        }

        if (results[1].status === 'fulfilled') {
          setResumes(
            asArray(
              results[1].value?.resumes || results[1].value
            )
          );
        }

        if (results[2].status === 'fulfilled') {
          setRecommendations(
            results[2].value || { recommendations: [] }
          );
        } else {
          setRecommendations({ recommendations: [] });
        }

        if (results[3].status === 'fulfilled') {
          setJobs(
            asArray(
              results[3].value?.jobs || results[3].value
            )
          );
        }

        if (results[4].status === 'fulfilled') {
          setPreferences(results[4].value);
        } else {
          setPreferences(null);
        }

        const failed = results.filter(
          (result) => result.status === 'rejected'
        );

        if (failed.length) {
          console.warn(
            'Some CareerPilot endpoints did not load:',
            failed.map((result) => result.reason)
          );
        }
      } catch (err) {
        if (!cancelled) {
          setError(
            err.message || 'Could not connect to CareerPilot backend.'
          );
        }
      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    };

    initialize();

    return () => {
      cancelled = true;
    };
  }, []);

  // SAVE JOBS TO LOCAL STORAGE
  React.useEffect(() => {
    localStorage.setItem(
      'careerpilot.saved',
      JSON.stringify(savedIds)
    );
  }, [savedIds]);

  // TOGGLE SAVED JOB
  const toggleSave = (id) => {
    if (id == null) return;

    const key = String(id);

    setSavedIds((previous) =>
      previous.includes(key)
        ? previous.filter((item) => item !== key)
        : [...previous, key]
    );

    notify(
      savedIds.includes(key)
        ? 'Removed from saved jobs'
        : 'Saved to your shortlist'
    );
  };

  // JOB SEARCH
  const searchJobs = async (params) => {
    setBusy(true);
    setError('');

    try {
      const data = await api.searchJobs(params);

      setJobs(asArray(data?.jobs || data));
    } catch (err) {
      setError(err.message || 'Job search failed.');
    } finally {
      setBusy(false);
    }
  };

  // RESUME UPLOAD
  const uploadResume = async (file) => {
    const id = candidateId;

    if (!id) {
      throw new Error(
        'No candidate record exists. Create a candidate before uploading a resume.'
      );
    }

    if (
      file.type !== 'application/pdf' &&
      !file.name.toLowerCase().endsWith('.pdf')
    ) {
      throw new Error('Please select a PDF file.');
    }

    if (file.size > 5 * 1024 * 1024) {
      throw new Error('The PDF must be 5 MB or smaller.');
    }

    const result = await api.uploadResume(id, file);

    await loadCore();

    notify('Resume uploaded and profile refreshed');

    return result;
  };

  // AI ASSISTANT
  const sendChat = (message) => {
    if (!candidateId) {
      throw new Error('Candidate account not found.');
    }

    return api.chat(candidateId, message);
  };

  // SHARED PAGE PROPS
  const pageProps = {
    profile,
    preferences,
    resumes,
    recommendations,
    jobs,
    loading: loading || busy,
    onNavigate: setActive,
    onRefresh: loadCore,
    onOpenJob: setSelectedJob,
    onSave: toggleSave,
    savedIds,
  };

  // JOB DETAILS MODAL
  const renderJobModal = () => {
    if (!selectedJob) return null;

    const job = selectedJob.job || selectedJob;

    const explanation = selectedJob.explanation || {};
    const breakdown = selectedJob.score_breakdown || {};

    const matchedRequired = asArray(
      selectedJob.matched_required_skills
    );

    const missingRequired = asArray(
      selectedJob.missing_required_skills
    );

    const matchedPreferred = asArray(
      selectedJob.matched_preferred_skills
    );

    const missingPreferred = asArray(
      selectedJob.missing_preferred_skills
    );

    const score = Number(selectedJob.match_score ?? 0);

    const formatSkill = (skill) =>
      typeof skill === 'string'
        ? skill
        : pick(skill?.name, skill?.skill, 'Skill');

    const breakdownLabels = {
      required_skills: 'Required skills',
      preferred_skills: 'Preferred skills',
      target_role: 'Target role',
      location: 'Location',
      work_mode: 'Work mode',
      salary: 'Salary',
    };

    const salaryMin = job.salary_min;
    const salaryMax = job.salary_max;

    const formatSalary = (value) =>
      `₹${(Number(value) / 100000).toFixed(1)} LPA`;

    const jobId = pick(
      selectedJob.job_id,
      job.id,
      job.job_id
    );

    const isSaved = savedIds.includes(String(jobId));

    return (
      <div
        className="modal-backdrop"
        onMouseDown={(event) => {
          if (event.target === event.currentTarget) {
            setSelectedJob(null);
          }
        }}
      >
        <div className="job-modal">
          <button
            className="modal-close"
            onClick={() => setSelectedJob(null)}
            aria-label="Close job details"
          >
            <X size={19} />
          </button>

          <div className="eyebrow">
            ROLE INTELLIGENCE
          </div>

          <h2>
            {pick(job.title, job.job_title, 'Job details')}
          </h2>

          <p className="modal-company">
            {pick(
              job.company,
              job.company_name,
              'Company'
            )}
          </p>

          <div className="job-meta">
            <span>
              <MapPin size={14} />
              {pick(
                job.location,
                'Location not specified'
              )}
            </span>

            <span>
              <BriefcaseBusiness size={14} />
              {pick(
                job.work_mode,
                'Work mode not specified'
              )}
            </span>
          </div>

          {salaryMin != null && salaryMax != null && (
            <p>
              <b>Salary:</b>{' '}
              {formatSalary(salaryMin)} – {formatSalary(salaryMax)}
            </p>
          )}

          {/* MATCH ASSESSMENT */}
          <div className="explanation-box">
            <Sparkles size={17} />

            <div>
              <h3>
                {explanation.assessment || 'Match assessment'}
              </h3>

              <p>
                {explanation.summary ||
                  'No explanation available.'}
              </p>

              <h2>
                {Number.isFinite(score)
                  ? `${score.toFixed(0)}%`
                  : '—'}{' '}
                Match
              </h2>
            </div>
          </div>

          {/* SCORE BREAKDOWN */}
          <h3>Match score breakdown</h3>

          <div className="modal-columns">
            {Object.entries(breakdownLabels).map(
              ([key, label]) => (
                <div key={key}>
                  <h4>{label}</h4>
                  <b>{breakdown[key] ?? 0} points</b>
                </div>
              )
            )}
          </div>

          {/* REQUIRED SKILLS */}
          <h3>Required skills</h3>

          <div className="modal-columns">
            <div>
              <h4>Matched skills</h4>

              {matchedRequired.length > 0
                ? matchedRequired.map((skill, index) => (
                    <span
                      className="skill-chip"
                      key={index}
                    >
                      {formatSkill(skill)}
                    </span>
                  ))
                : 'None'}
            </div>

            <div>
              <h4>Missing skills</h4>

              {missingRequired.length > 0
                ? missingRequired.map((skill, index) => (
                    <span
                      className="skill-chip gap"
                      key={index}
                    >
                      {formatSkill(skill)}
                    </span>
                  ))
                : 'None'}
            </div>
          </div>

          {/* PREFERRED SKILLS */}
          <h3>Preferred skills</h3>

          <div className="modal-columns">
            <div>
              <h4>Matched preferred skills</h4>

              {matchedPreferred.length > 0
                ? matchedPreferred.map((skill, index) => (
                    <span
                      className="skill-chip"
                      key={index}
                    >
                      {formatSkill(skill)}
                    </span>
                  ))
                : 'None'}
            </div>

            <div>
              <h4>Missing preferred skills</h4>

              {missingPreferred.length > 0
                ? missingPreferred.map((skill, index) => (
                    <span
                      className="skill-chip gap"
                      key={index}
                    >
                      {formatSkill(skill)}
                    </span>
                  ))
                : 'None'}
            </div>
          </div>

          {/* EXPLANATION SECTIONS */}
          {[
            {
              key: 'strengths',
              heading: 'Why this role matches',
            },
            {
              key: 'skill_gaps',
              heading: 'Areas to improve',
            },
            {
              key: 'preference_alignment',
              heading: 'Preference alignment',
            },
          ].map(({ key, heading }) => {
            const entries = asArray(explanation[key]);

            if (!entries.length) return null;

            return (
              <section key={key}>
                <h3>{heading}</h3>

                <ul>
                  {entries.map((entry, index) => (
                    <li key={index}>{entry}</li>
                  ))}
                </ul>
              </section>
            );
          })}

          {/* SAVE JOB */}
          <button
            className="btn btn-primary full-width"
            onClick={() => toggleSave(jobId)}
            disabled={jobId == null}
          >
            {isSaved
              ? 'Remove saved role'
              : 'Save this role'}
          </button>
        </div>
      </div>
    );
  };

  // APPLICATION UI
  return (
    <Layout
      active={active}
      onNavigate={setActive}
      dark={dark}
      setDark={setDark}
      candidate={candidate}
    >
      {/* ERROR MESSAGE */}
      {error && (
        <Notice type="error">
          {error}

          <button
            className="inline-retry"
            onClick={loadCore}
          >
            Retry
          </button>
        </Notice>
      )}

      {/* INITIAL LOADING */}
      {loading && (
        <div className="initial-loading">
          <div className="loading-spinner" />

          <span>
            Connecting to your CareerPilot workspace…
          </span>
        </div>
      )}

      {/* NO CANDIDATE */}
      {!loading && !candidate && (
        <div className="setup-state">
          <div className="empty-icon">
            <AlertCircle />
          </div>

          <h2>No candidate account found</h2>

          <p>
            The backend returned an empty candidate list.
            Create a candidate using POST /candidates/,
            then refresh this page.
          </p>

          <button
            className="btn btn-primary"
            onClick={loadCore}
          >
            Refresh candidates
          </button>
        </div>
      )}

      {/* APPLICATION PAGES */}
      {candidate && (
        <>
          {active === 'dashboard' && (
            <Dashboard {...pageProps} />
          )}

          {active === 'explore' && (
            <Explore
              {...pageProps}
              onSearch={searchJobs}
            />
          )}

          {active === 'profile' && (
            <Profile
              profile={profile}
              preferences={preferences}
              resumes={resumes}
              loading={loading}
              onUpload={uploadResume}
              onRefresh={loadCore}
            />
          )}

          {active === 'saved' && (
            <Saved {...pageProps} />
          )}

          {active === 'analytics' && (
            <Analytics {...pageProps} />
          )}

          {active === 'assistant' && (
            <Assistant
              candidateId={candidateId}
              onSend={sendChat}
            />
          )}
        </>
      )}

      {/* TOAST NOTIFICATION */}
      {toast && (
        <div className="toast">
          <CheckCircle2 size={16} />
          {toast}
        </div>
      )}

      {/* JOB DETAILS */}
      {renderJobModal()}

      {/* GLOBAL FLOATING CAREERPILOT ASSISTANT */}
      {candidate && (
        <FloatingAssistant
          candidateId={candidateId}
          onSend={sendChat}
        />
      )}
    </Layout>
  );
}
