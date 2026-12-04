
import React from 'react';

import {
  UploadCloud,
  FileText,
  UserRound,
  Code2,
  RefreshCw,
  Save,
  BriefcaseBusiness,
  MapPin,
  SlidersHorizontal,
} from 'lucide-react';

import {
  PageHeading,
  Notice,
  EmptyState,
} from '../components/UI';

import {
  asArray,
  pick,
  api,
} from '../api/client';

export default function Profile({
  profile,
  preferences,
  resumes,
  loading,
  onUpload,
  onRefresh,
}) {
  // -------------------------------------
  // RESUME STATE
  // -------------------------------------

  const [file, setFile] = React.useState(null);
  const [busy, setBusy] = React.useState(false);
  const [notice, setNotice] = React.useState(null);

  // -------------------------------------
  // PREFERENCE STATE
  // -------------------------------------

  const [savingPreferences, setSavingPreferences] =
    React.useState(false);

  const [preferenceForm, setPreferenceForm] =
    React.useState({
      target_roles: '',
      preferred_locations: '',
      preferred_skills: '',
      excluded_skills: '',
      work_mode: '',
      minimum_salary: '',
    });

  // -------------------------------------
  // PARSED PROFILE DATA
  // -------------------------------------

  const parsed =
    profile?.profile ||
    profile?.parsed_data ||
    {};

  const skills = asArray(
    pick(
      parsed.skills,
      parsed.extracted_skills,
      profile?.skills
    )
  );

  const candidateId =
    profile?.candidate_id ??
    profile?.id;

  // -------------------------------------
  // LOAD PREFERENCES INTO FORM
  // -------------------------------------

  React.useEffect(() => {
    if (!preferences) return;

    setPreferenceForm({
      target_roles: asArray(
        preferences.target_roles
      ).join(', '),

      preferred_locations: asArray(
        preferences.preferred_locations
      ).join(', '),

      preferred_skills: asArray(
        preferences.preferred_skills
      ).join(', '),

      excluded_skills: asArray(
        preferences.excluded_skills
      ).join(', '),

      work_mode: preferences.work_mode || '',

      minimum_salary:
        preferences.minimum_salary != null
          ? String(preferences.minimum_salary)
          : '',
    });
  }, [preferences]);

  // -------------------------------------
  // UPDATE FORM
  // -------------------------------------

  const updatePreference = (field, value) => {
    setPreferenceForm((previous) => ({
      ...previous,
      [field]: value,
    }));
  };

  const parseCommaSeparated = (value) =>
    value
      .split(',')
      .map((item) => item.trim())
      .filter(Boolean);

  // -------------------------------------
  // RESUME UPLOAD
  // -------------------------------------

  const upload = async (event) => {
    event.preventDefault();

    if (!file) return;

    setBusy(true);
    setNotice(null);

    try {
      const result = await onUpload(file);

      setNotice({
        type: 'success',
        text:
          result?.message ||
          'Resume uploaded and processed successfully.',
      });

      setFile(null);
    } catch (error) {
      setNotice({
        type: 'error',
        text: error.message || 'Resume upload failed.',
      });
    } finally {
      setBusy(false);
    }
  };

  // -------------------------------------
  // SAVE CAREER PREFERENCES
  // -------------------------------------

  const savePreferences = async (event) => {
    event.preventDefault();

    if (!candidateId) {
      setNotice({
        type: 'error',
        text: 'Candidate ID is unavailable.',
      });
      return;
    }

    const salary = Number(
      preferenceForm.minimum_salary
    );

    if (
      preferenceForm.minimum_salary !== '' &&
      (!Number.isFinite(salary) || salary < 0)
    ) {
      setNotice({
        type: 'error',
        text: 'Enter a valid minimum salary.',
      });
      return;
    }

    const payload = {
      target_roles: parseCommaSeparated(
        preferenceForm.target_roles
      ),

      preferred_locations: parseCommaSeparated(
        preferenceForm.preferred_locations
      ),

      preferred_skills: parseCommaSeparated(
        preferenceForm.preferred_skills
      ),

      excluded_skills: parseCommaSeparated(
        preferenceForm.excluded_skills
      ),

      work_mode: preferenceForm.work_mode || null,

      minimum_salary:
        preferenceForm.minimum_salary === ''
          ? null
          : salary,
    };

    setSavingPreferences(true);
    setNotice(null);

    try {
      await api.savePreferences(
        candidateId,
        payload
      );

      await onRefresh?.();

      setNotice({
        type: 'success',
        text: 'Career preferences updated successfully.',
      });
    } catch (error) {
      setNotice({
        type: 'error',
        text:
          error.message ||
          'Could not save career preferences.',
      });
    } finally {
      setSavingPreferences(false);
    }
  };

  // -------------------------------------
  // UI
  // -------------------------------------

  return (
    <>
      <PageHeading
        eyebrow="YOUR PROFESSIONAL STORY"
        title="Candidate profile."
        subtitle="Manage your professional profile, resume and career preferences."
        action={
          <button
            className="btn btn-secondary"
            onClick={onRefresh}
            type="button"
          >
            <RefreshCw size={15} />
            Refresh
          </button>
        }
      />

      {notice && (
        <Notice type={notice.type}>
          {notice.text}
        </Notice>
      )}

      {/* -------------------------------- */}
      {/* CANDIDATE PROFILE */}
      {/* -------------------------------- */}

      <div className="profile-grid">

        <section className="panel profile-main">

          <div className="profile-avatar">
            <UserRound size={27} />
          </div>

          <div>
            <div className="eyebrow">
              CANDIDATE RECORD
            </div>

            <h2>
              {pick(
                profile?.candidate_name,
                profile?.name,
                'Candidate'
              )}
            </h2>

            <p>
              {pick(
                profile?.candidate_email,
                profile?.email,
                'Email not available'
              )}
            </p>
          </div>

          <div className="profile-divider" />

          <h3>Extracted profile data</h3>

          {loading ? (
            <div className="loading-line">
              Loading profile…
            </div>
          ) : (
            <>
              <p className="profile-summary">
                {pick(
                  parsed.summary,
                  parsed.professional_summary,
                  'No professional summary was returned by the resume parser yet.'
                )}
              </p>

              <div className="detail-grid">

                <div>
                  <span>Candidate ID</span>
                  <b>
                    {profile?.candidate_id ?? '—'}
                  </b>
                </div>

                <div>
                  <span>Latest resume ID</span>
                  <b>
                    {profile?.resume_id ?? '—'}
                  </b>
                </div>

                <div>
                  <span>Target role</span>
                  <b>
                    {pick(
                      parsed.target_role,
                      parsed.desired_role,
                      'Not specified'
                    )}
                  </b>
                </div>

                <div>
                  <span>Location</span>
                  <b>
                    {pick(
                      parsed.location,
                      parsed.preferred_location,
                      'Not specified'
                    )}
                  </b>
                </div>

              </div>
            </>
          )}

        </section>

        {/* -------------------------------- */}
        {/* RESUME UPLOAD */}
        {/* -------------------------------- */}

        <section className="panel upload-panel">

          <div className="panel-heading">

            <div>
              <div className="eyebrow">
                RESUME INGESTION
              </div>

              <h3>Update your resume</h3>
            </div>

            <div className="panel-icon">
              <UploadCloud size={19} />
            </div>

          </div>

          <p>
            Upload a PDF (maximum 5 MB). Your file
            will be processed by the FastAPI resume
            extraction endpoint.
          </p>

          <form onSubmit={upload}>

            <label className="dropzone">

              <UploadCloud size={25} />

              <b>
                {file
                  ? file.name
                  : 'Choose a PDF resume'}
              </b>

              <span>
                PDF format · up to 5 MB
              </span>

              <input
                type="file"
                accept="application/pdf,.pdf"
                onChange={(event) =>
                  setFile(
                    event.target.files?.[0] || null
                  )
                }
              />

            </label>

            <button
              type="submit"
              className="btn btn-primary full-width"
              disabled={!file || busy}
            >
              {busy
                ? 'Processing resume…'
                : 'Upload and analyse'}
            </button>

          </form>

        </section>

      </div>

      {/* -------------------------------- */}
      {/* EXTRACTED SKILLS */}
      {/* -------------------------------- */}

      <section className="section-block">

        <div className="section-title">

          <div>
            <div className="eyebrow">
              RESUME INTELLIGENCE
            </div>

            <h2>Skills extracted</h2>
          </div>

          <span className="count-label">
            {skills.length} skills
          </span>

        </div>

        {skills.length > 0 ? (

          <div className="skills-panel">

            {skills.map((skill, index) => {
              const label =
                typeof skill === 'string'
                  ? skill
                  : pick(
                      skill.name,
                      skill.skill,
                      skill.title,
                      'Skill'
                    );

              return (
                <span
                  className="skill-chip"
                  key={`${label}-${index}`}
                >
                  <Code2 size={13} />
                  {label}
                </span>
              );
            })}

          </div>

        ) : (

          <EmptyState
            icon={Code2}
            title="No extracted skills yet"
            description="Upload your resume to populate this section from your backend parser."
          />

        )}

      </section>

      {/* -------------------------------- */}
      {/* CAREER PREFERENCES */}
      {/* -------------------------------- */}

      <section className="section-block">

        <div className="section-title">

          <div>
            <div className="eyebrow">
              CAREER PERSONALIZATION
            </div>

            <h2>Your career preferences</h2>
          </div>

          <SlidersHorizontal size={21} />

        </div>

        <form
          className="panel preferences-panel"
          onSubmit={savePreferences}
        >

          <div className="preference-field">

            <label>
              <BriefcaseBusiness size={15} />
              Target roles
            </label>

            <input
              value={preferenceForm.target_roles}
              onChange={(event) =>
                updatePreference(
                  'target_roles',
                  event.target.value
                )
              }
              placeholder="Software Engineer, AI Engineer"
            />

            <span>
              Separate multiple roles with commas.
            </span>

          </div>

          <div className="preference-field">

            <label>
              <MapPin size={15} />
              Preferred locations
            </label>

            <input
              value={preferenceForm.preferred_locations}
              onChange={(event) =>
                updatePreference(
                  'preferred_locations',
                  event.target.value
                )
              }
              placeholder="Bengaluru, Hyderabad, Remote"
            />

            <span>
              Add cities or Remote as a location preference.
            </span>

          </div>

          <div className="preference-field">

            <label>
              <Code2 size={15} />
              Preferred skills
            </label>

            <input
              value={preferenceForm.preferred_skills}
              onChange={(event) =>
                updatePreference(
                  'preferred_skills',
                  event.target.value
                )
              }
              placeholder="Python, React, FastAPI, SQL"
            />

            <span>
              Skills you want to work with.
            </span>

          </div>

          <div className="preference-field">

            <label>
              <Code2 size={15} />
              Excluded skills
            </label>

            <input
              value={preferenceForm.excluded_skills}
              onChange={(event) =>
                updatePreference(
                  'excluded_skills',
                  event.target.value
                )
              }
              placeholder="PHP, WordPress"
            />

            <span>
              Jobs containing these skills are excluded by the matcher.
            </span>

          </div>

          <div className="preference-field">

            <label>
              Preferred work mode
            </label>

            <select
              value={preferenceForm.work_mode}
              onChange={(event) =>
                updatePreference(
                  'work_mode',
                  event.target.value
                )
              }
            >
              <option value="">
                No preference
              </option>

              <option value="Remote">
                Remote
              </option>

              <option value="Hybrid">
                Hybrid
              </option>

              <option value="On-site">
                On-site
              </option>
            </select>

          </div>

          <div className="preference-field">

            <label>
              Minimum expected salary (₹)
            </label>

            <input
              type="number"
              min="0"
              value={preferenceForm.minimum_salary}
              onChange={(event) =>
                updatePreference(
                  'minimum_salary',
                  event.target.value
                )
              }
              placeholder="800000"
            />

            <span>
              Example: 800000 means ₹8 LPA.
            </span>

          </div>

          <div className="preference-actions">

            <button
              type="submit"
              className="btn btn-primary"
              disabled={savingPreferences}
            >
              <Save size={16} />

              {savingPreferences
                ? 'Saving preferences…'
                : 'Save preferences'}
            </button>

          </div>

        </form>

      </section>

      {/* -------------------------------- */}
      {/* RESUME HISTORY */}
      {/* -------------------------------- */}

      <section className="section-block">

        <div className="section-title">

          <div>
            <div className="eyebrow">
              UPLOAD HISTORY
            </div>

            <h2>Your resumes</h2>
          </div>

        </div>

        {asArray(resumes).length > 0 ? (

          <div className="resume-list">

            {asArray(resumes).map((resume, index) => {

              const resumeId =
                resume.id || resume.resume_id;

              return (
                <div
                  className="resume-row"
                  key={resumeId || index}
                >

                  <FileText size={18} />

                  <div>
                    <b>
                      {pick(
                        resume.filename,
                        resume.file_name,
                        resume.name,
                        `Resume ${resumeId || index + 1}`
                      )}
                    </b>

                    <span>
                      {pick(
                        resume.uploaded_at,
                        resume.created_at,
                        'Uploaded resume'
                      )}
                    </span>
                  </div>

                  <span className="count-label">
                    {resumeId
                      ? `#${resumeId}`
                      : 'PDF'}
                  </span>

                </div>
              );
            })}

          </div>

        ) : (

          <p className="muted">
            No resume history returned yet.
          </p>

        )}

      </section>
    </>
  );
}
