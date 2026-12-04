
import React from 'react';

import {
  ChartNoAxesCombined,
  Target,
  BriefcaseBusiness,
  TrendingUp,
  Award,
} from 'lucide-react';

import {
  PageHeading,
  StatCard,
  EmptyState,
} from '../components/UI';

import {
  asArray,
  pick,
} from '../api/client';

export default function Analytics({
  profile,
  recommendations,
  jobs,
}) {
  // -------------------------------------
  // RECOMMENDATION DATA
  // -------------------------------------

  const recs = asArray(
    recommendations?.recommendations
  );

  const jobList = asArray(jobs);

  // -------------------------------------
  // MATCH SCORES
  // -------------------------------------

  const scores = recs
    .map((item) =>
      Number(
        pick(
          item.match_score,
          item.matchScore,
          item.score
        )
      )
    )
    .filter(
      (score) =>
        Number.isFinite(score) &&
        score >= 0 &&
        score <= 100
    );

  const averageScore = scores.length
    ? Math.round(
        scores.reduce((total, score) => total + score, 0) /
        scores.length
      )
    : null;

  const highestScore = scores.length
    ? Math.max(...scores)
    : null;

  // -------------------------------------
  // SCORE DISTRIBUTION
  // -------------------------------------

  const distribution = {
    excellent: scores.filter((score) => score >= 80).length,
    good: scores.filter(
      (score) => score >= 65 && score < 80
    ).length,
    moderate: scores.filter(
      (score) => score >= 50 && score < 65
    ).length,
    low: scores.filter((score) => score < 50).length,
  };

  // -------------------------------------
  // MATCHED SKILL FREQUENCY
  // -------------------------------------

  const skillCounts = {};

  recs.forEach((item) => {
    asArray(item.matched_required_skills).forEach(
      (skill) => {
        const name =
          typeof skill === 'string'
            ? skill
            : pick(skill?.name, skill?.skill);

        if (name) {
          const normalized = String(name).trim();

          skillCounts[normalized] =
            (skillCounts[normalized] || 0) + 1;
        }
      }
    );
  });

  const skills = Object.entries(skillCounts)
    .sort((a, b) => b[1] - a[1])
    .slice(0, 8);

  const maximumSkillFrequency = skills.length
    ? Math.max(...skills.map((item) => item[1]))
    : 0;

  // -------------------------------------
  // PROFILE DATA
  // -------------------------------------

  const hasResume = Boolean(
    profile?.resume_id
  );

  // -------------------------------------
  // UI
  // -------------------------------------

  return (
    <>
      <PageHeading
        eyebrow="CAREER INTELLIGENCE"
        title="Your market snapshot."
        subtitle="A transparent summary derived from your profile, job catalogue and recommendation engine—not synthetic trend data."
      />

      {/* -------------------------------- */}
      {/* KEY METRICS */}
      {/* -------------------------------- */}

      <div className="stats-grid">

        <StatCard
          label="Roles evaluated"
          value={recs.length}
          description="Returned by recommendation engine"
          icon={BriefcaseBusiness}
          tone="orange"
        />

        <StatCard
          label="Average match"
          value={
            averageScore === null
              ? '—'
              : `${averageScore}%`
          }
          description="Across returned recommendations"
          icon={Target}
          tone="green"
        />

        <StatCard
          label="Jobs in catalogue"
          value={jobList.length}
          description="Current jobs endpoint response"
          icon={ChartNoAxesCombined}
        />

        <StatCard
          label="Resume profile"
          value={hasResume ? 'Available' : 'Pending'}
          description={
            hasResume
              ? `Latest resume #${profile.resume_id}`
              : 'No parsed resume available'
          }
          icon={TrendingUp}
        />

      </div>

      {/* -------------------------------- */}
      {/* RECOMMENDATION QUALITY */}
      {/* -------------------------------- */}

      <section className="section-block">

        <div className="section-title">

          <div>
            <div className="eyebrow">
              MATCH QUALITY
            </div>

            <h2>Recommendation score distribution</h2>
          </div>

          <Award size={21} />

        </div>

        {scores.length > 0 ? (

          <>
            <div className="panel score-summary">

              <div>
                <span>Highest compatibility</span>
                <h2>{highestScore}%</h2>
              </div>

              <div>
                <span>Average compatibility</span>
                <h2>{averageScore}%</h2>
              </div>

              <div>
                <span>Evaluated roles</span>
                <h2>{scores.length}</h2>
              </div>

            </div>

            <div className="panel score-distribution">

              {recs
                .filter((item) => {
                  const score = Number(
                    pick(
                      item.match_score,
                      item.matchScore,
                      item.score
                    )
                  );

                  return (
                    Number.isFinite(score) &&
                    score >= 0 &&
                    score <= 100
                  );
                })
                .slice(0, 10)
                .map((item, index) => {

                  const score = Number(
                    pick(
                      item.match_score,
                      item.matchScore,
                      item.score
                    )
                  );

                  const job = item.job || item;

                  const title = pick(
                    job.title,
                    job.job_title,
                    `Role ${index + 1}`
                  );

                  return (
                    <div
                      className="score-row"
                      key={
                        item.job_id ||
                        item.id ||
                        index
                      }
                    >

                      <span title={title}>
                        {title}
                      </span>

                      <div className="bar-track">
                        <i
                          style={{
                            width: `${score}%`,
                          }}
                        />
                      </div>

                      <b>{Math.round(score)}%</b>

                    </div>
                  );
                })}

            </div>

          </>

        ) : (

          <EmptyState
            icon={Target}
            title="Not enough recommendation data"
            description="Once the backend returns recommendations with compatibility scores, this section will calculate your score distribution."
          />

        )}

      </section>

      {/* -------------------------------- */}
      {/* SCORE CATEGORIES */}
      {/* -------------------------------- */}

      {scores.length > 0 && (

        <section className="section-block">

          <div className="section-title">
            <div>
              <div className="eyebrow">
                COMPATIBILITY BREAKDOWN
              </div>

              <h2>Match quality categories</h2>
            </div>
          </div>

          <div className="stats-grid">

            <StatCard
              label="Strong matches"
              value={distribution.excellent}
              description="80–100% compatibility"
              icon={Award}
              tone="green"
            />

            <StatCard
              label="Good matches"
              value={distribution.good}
              description="65–79% compatibility"
              icon={Target}
            />

            <StatCard
              label="Moderate matches"
              value={distribution.moderate}
              description="50–64% compatibility"
              icon={TrendingUp}
            />

            <StatCard
              label="Low matches"
              value={distribution.low}
              description="Below 50% compatibility"
              icon={BriefcaseBusiness}
            />

          </div>

        </section>

      )}

      {/* -------------------------------- */}
      {/* SKILL ALIGNMENT */}
      {/* -------------------------------- */}

      <section className="section-block">

        <div className="section-title">

          <div>
            <div className="eyebrow">
              SKILL ALIGNMENT
            </div>

            <h2>Most frequently matched skills</h2>
          </div>

          <span className="count-label">
            {skills.length} skills
          </span>

        </div>

        {skills.length > 0 ? (

          <div className="panel skill-frequency">

            {skills.map(([name, count]) => (

              <div
                className="frequency-row"
                key={name}
              >

                <span>{name}</span>

                <div className="frequency-track">
                  <i
                    style={{
                      width: `${
                        (count / maximumSkillFrequency) * 100
                      }%`,
                    }}
                  />
                </div>

                <b>
                  {count}{' '}
                  {count === 1 ? 'role' : 'roles'}
                </b>

              </div>

            ))}

          </div>

        ) : (

          <EmptyState
            icon={ChartNoAxesCombined}
            title="No matched skill data"
            description="Matched skill details are not available in the current recommendation response."
          />

        )}

      </section>

    </>
  );
}
