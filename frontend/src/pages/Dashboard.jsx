
import React from 'react';

import {
  ArrowUpRight,
  BriefcaseBusiness,
  Target,
  FileText,
  Sparkles,
  RefreshCw,
} from 'lucide-react';

import {
  PageHeading,
  StatCard,
  JobCard,
  EmptyState,
} from '../components/UI';

import { asArray, pick } from '../api/client';

export default function Dashboard({
  profile,
  resumes = [],
  recommendations,
  loading,
  onNavigate,
  onRefresh,
  onOpenJob,
  onSave,
  savedIds = [],
}) {
  // Candidate profile
  const candidateProfile = profile?.profile || profile || {};

  const candidateName = pick(
    profile?.candidate_name,
    profile?.name,
    candidateProfile?.name,
    'there'
  );

  const firstName = String(candidateName).trim().split(/\s+/)[0];

  // Recommendations
  const recs = asArray(recommendations?.recommendations);

  // Resume information
  const resumeList = asArray(resumes);

  const latestResume =
    resumeList.length > 0
      ? resumeList[resumeList.length - 1]
      : null;

  const resumeId = pick(
    profile?.resume_id,
    latestResume?.id,
    latestResume?.resume_id
  );

  // Extract skills from the available profile structure
  const skills = asArray(
    candidateProfile?.skills ||
    candidateProfile?.parsed_data?.skills ||
    candidateProfile?.parsed_data?.technical_skills
  );

  const resumeUploaded = Boolean(resumeId || latestResume);

  return (
    <>
      <PageHeading
        eyebrow="YOUR CAREER, IN FOCUS"
        title={`Good to see you, ${firstName}.`}
        subtitle="Your career workspace, powered by the profile and opportunities in your CareerPilot backend."
        action={
          <button
            className="btn btn-secondary"
            onClick={onRefresh}
            disabled={loading}
          >
            <RefreshCw size={16} />
            Refresh data
          </button>
        }
      />

      {/* WELCOME PANEL */}
      <section className="welcome-panel">
        <div>
          <div className="welcome-kicker">
            <Sparkles size={15} />
            CAREERPILOT INTELLIGENCE
          </div>

          <h2>
            Make your next move
            <br />
            <em>with confidence.</em>
          </h2>

          <p>
            Explore opportunities matched against your uploaded
            resume and candidate profile.
          </p>

          <button
            className="btn btn-light"
            onClick={() => onNavigate('explore')}
          >
            Explore matched jobs
            <ArrowUpRight size={16} />
          </button>
        </div>

        <div className="welcome-art">
          <div className="orbit orbit-one" />
          <div className="orbit orbit-two" />

          <div className="pilot-face">
            <span>• •</span>
            <i />
          </div>

          <div className="floating-chip chip-a">
            ✦ Profile aware
          </div>

          <div className="floating-chip chip-b">
            ↗ Match insights
          </div>
        </div>
      </section>

      {/* PROFILE STATISTICS */}
      <div className="stats-grid">
        <StatCard
          label="Recommended roles"
          value={recs.length}
          detail="Returned by your matcher"
          icon={BriefcaseBusiness}
        />

        <StatCard
          label="Profile skills"
          value={skills.length || '—'}
          detail="Extracted from your latest resume"
          icon={Target}
          accent="orange"
        />

        <StatCard
          label="Resume status"
          value={resumeUploaded ? 'Uploaded' : 'Not uploaded'}
          detail={
            resumeUploaded
              ? `Resume #${resumeId}`
              : 'Upload a PDF to build your profile'
          }
          icon={FileText}
          accent="green"
        />
      </div>

      {/* RECOMMENDED OPPORTUNITIES */}
      <section className="section-block">
        <div className="section-title">
          <div>
            <div className="eyebrow">
              MATCHED FOR YOUR PROFILE
            </div>

            <h2>Recommended opportunities</h2>
          </div>

          <button
            className="text-btn"
            onClick={() => onNavigate('explore')}
          >
            View all
            <ArrowUpRight size={15} />
          </button>
        </div>

        {loading ? (
          <div className="loading-line">
            Loading recommendations…
          </div>
        ) : recs.length > 0 ? (
          <div className="jobs-grid">
            {recs.slice(0, 4).map((recommendation, index) => {
              const jobId = pick(
                recommendation.job_id,
                recommendation.job?.id,
                recommendation.id,
                index
              );

              return (
                <JobCard
                  key={jobId}
                  item={recommendation}
                  onOpen={onOpenJob}
                  onSave={onSave}
                  saved={savedIds.includes(String(jobId))}
                />
              );
            })}
          </div>
        ) : (
          <EmptyState
            title="No recommendations yet"
            body="Upload your resume and complete your candidate profile. CareerPilot will use the recommendation engine to find relevant roles."
            action={
              <button
                className="btn btn-primary"
                onClick={() => onNavigate('profile')}
              >
                Complete profile
              </button>
            }
          />
        )}
      </section>

      {/* ASSISTANT CALLOUT */}
      <section className="bottom-callout">
        <div className="callout-icon">
          <Sparkles size={20} />
        </div>

        <div>
          <b>Have a career question?</b>

          <p>
            Ask Pilot about skill gaps, role fit, or the next
            step in your search.
          </p>
        </div>

        <button
          className="btn btn-secondary"
          onClick={() => onNavigate('assistant')}
        >
          Chat with Pilot
          <ArrowUpRight size={15} />
        </button>
      </section>
    </>
  );
}
