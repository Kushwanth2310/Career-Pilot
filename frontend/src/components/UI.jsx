
import React from 'react';

import {
  ArrowUpRight,
  BriefcaseBusiness,
  MapPin,
  Bookmark,
  Sparkles,
  AlertCircle,
  CheckCircle2,
  RefreshCw,
} from 'lucide-react';

import {
  pick,
  titleCase,
  asArray,
} from '../api/client';

// --------------------------------------------------
// PAGE HEADING
// --------------------------------------------------

export function PageHeading({
  eyebrow,
  title,
  subtitle,
  action,
}) {
  return (
    <div className="page-heading">
      <div>
        {eyebrow && (
          <div className="eyebrow">{eyebrow}</div>
        )}

        <h1>{title}</h1>

        {subtitle && (
          <p>{subtitle}</p>
        )}
      </div>

      {action && (
        <div className="page-heading-action">
          {action}
        </div>
      )}
    </div>
  );
}

// --------------------------------------------------
// STAT CARD
// --------------------------------------------------

export function StatCard({
  label,
  value,
  change,
  icon: Icon,
  tone,
  description,
}) {
  return (
    <div className={`stat-card ${tone || ''}`}>
      <div className="stat-card-top">
        <span>{label}</span>

        {Icon && (
          <div className="stat-icon">
            <Icon size={19} />
          </div>
        )}
      </div>

      <div className="stat-card-value">
        {value ?? '—'}
      </div>

      {(change || description) && (
        <div className="stat-card-bottom">
          {change && (
            <span className="stat-change">
              {change}
            </span>
          )}

          {description && (
            <span>{description}</span>
          )}
        </div>
      )}
    </div>
  );
}

// --------------------------------------------------
// NOTICE
// --------------------------------------------------

export function Notice({
  type = 'info',
  children,
}) {
  const Icon =
    type === 'error'
      ? AlertCircle
      : type === 'success'
        ? CheckCircle2
        : Sparkles;

  return (
    <div className={`notice notice-${type}`}>
      <Icon size={17} />

      <div className="notice-content">
        {children}
      </div>
    </div>
  );
}

// --------------------------------------------------
// SKILL LABEL
// --------------------------------------------------

function SkillLabel({ skill, variant = '' }) {
  const value =
    typeof skill === 'string'
      ? skill
      : pick(skill?.name, skill?.skill, 'Skill');

  return (
    <span className={`skill-chip ${variant}`}>
      {value}
    </span>
  );
}

// --------------------------------------------------
// SALARY FORMATTER
// --------------------------------------------------

function formatSalary(amount) {
  const value = Number(amount);

  if (!Number.isFinite(value)) {
    return null;
  }

  if (value >= 100000) {
    return `₹${(value / 100000).toFixed(1)} LPA`;
  }

  return `₹${value.toLocaleString('en-IN')}`;
}

// --------------------------------------------------
// JOB CARD
// Supports both:
// 1. Normal job objects
// 2. Recommendation API objects
// --------------------------------------------------

export function JobCard({
  item,
  onOpen,
  onSave,
  saved,
}) {
  const job = item?.job || item || {};

  const id = pick(
    item?.job_id,
    job?.id,
    job?.job_id
  );

  const rawScore = pick(
    item?.match_score,
    item?.matchScore,
    item?.score
  );

  const score =
    rawScore !== undefined
      ? Number(rawScore)
      : null;

  const hasScore =
    score !== null && Number.isFinite(score);

  const matchedSkills = asArray(
    pick(
      item?.matched_required_skills,
      item?.matched_skills,
      item?.matchedSkills
    )
  );

  const missingSkills = asArray(
    item?.missing_required_skills
  );

  const salaryMin = pick(
    job?.salary_min,
    item?.salary_min
  );

  const salaryMax = pick(
    job?.salary_max,
    item?.salary_max
  );

  const salary =
    salaryMin != null && salaryMax != null
      ? `${formatSalary(salaryMin)} – ${formatSalary(salaryMax)}`
      : salaryMin != null
        ? `From ${formatSalary(salaryMin)}`
        : salaryMax != null
          ? `Up to ${formatSalary(salaryMax)}`
          : null;

  const company = pick(
    job?.company,
    job?.company_name,
    'Company not provided'
  );

  const title = pick(
    job?.title,
    job?.job_title,
    'Untitled role'
  );

  const location = pick(
    job?.location,
    'Location not specified'
  );

  const workMode = pick(
    job?.work_mode,
    'Work mode not specified'
  );

  return (
    <article className="job-card">

      {/* JOB HEADER */}
      <div className="job-card-head">

        <div className="company-mark">
          {String(company).slice(0, 2).toUpperCase()}
        </div>

        <div className="job-title-wrap">
          <h3>{title}</h3>
          <p>{company}</p>
        </div>

        {hasScore && (
          <div className="match-pill">
            <b>{Math.round(score)}%</b>
            <span>match</span>
          </div>
        )}
      </div>

      {/* JOB INFORMATION */}
      <div className="job-meta">

        <span>
          <MapPin size={14} />
          {location}
        </span>

        <span>
          <BriefcaseBusiness size={14} />
          {titleCase(workMode)}
        </span>

        {salary && (
          <span>{salary}</span>
        )}

      </div>

      {/* MATCHED SKILLS */}
      {matchedSkills.length > 0 && (
        <div className="skill-chips">
          {matchedSkills.slice(0, 4).map(
            (skill, index) => (
              <SkillLabel
                key={`${String(
                  typeof skill === 'string'
                    ? skill
                    : skill?.name || index
                )}-${index}`}
                skill={skill}
              />
            )
          )}

          {matchedSkills.length > 4 && (
            <span className="skill-chip">
              +{matchedSkills.length - 4} more
            </span>
          )}
        </div>
      )}

      {/* JOB ACTIONS */}
      <div className="job-card-foot">

        <button
          className="text-btn"
          onClick={() => onOpen?.(item)}
          type="button"
        >
          <ArrowUpRight size={15} />
          View match details
        </button>

        <button
          className={`save-btn ${saved ? 'saved' : ''}`}
          onClick={() => onSave?.(id)}
          disabled={id == null}
          type="button"
        >
          <Bookmark
            size={16}
            fill={saved ? 'currentColor' : 'none'}
          />

          {saved ? 'Saved' : 'Save'}
        </button>

      </div>
    </article>
  );
}

// --------------------------------------------------
// EMPTY STATE
// --------------------------------------------------

export function EmptyState({
  icon: Icon = Sparkles,
  title = 'Nothing here yet',
  description,
  action,
}) {
  return (
    <div className="empty-state">

      <div className="empty-icon">
        <Icon size={25} />
      </div>

      <h3>{title}</h3>

      {description && (
        <p>{description}</p>
      )}

      {action && (
        <div className="empty-state-action">
          {action}
        </div>
      )}

    </div>
  );
}

// --------------------------------------------------
// LOADING STATE
// --------------------------------------------------

export function LoadingState({
  message = 'Loading your workspace...',
}) {
  return (
    <div className="loading-state">
      <RefreshCw
        size={20}
        className="loading-spinner"
      />

      <span>{message}</span>
    </div>
  );
}
