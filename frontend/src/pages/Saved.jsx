
import React from 'react';

import { Bookmark, BriefcaseBusiness } from 'lucide-react';

import {
  PageHeading,
  JobCard,
  EmptyState,
} from '../components/UI';

import { asArray } from '../api/client';

export default function Saved({
  recommendations,
  jobs,
  savedIds = [],
  onSave,
  onOpenJob,
}) {
  // -------------------------------------
  // COLLECT AVAILABLE JOBS
  // -------------------------------------

  const allJobs = [
    ...asArray(recommendations?.recommendations),
    ...asArray(jobs),
  ];

  // -------------------------------------
  // NORMALIZE JOB ID
  // -------------------------------------

  const getJobId = (item) =>
    item?.job_id ??
    item?.id ??
    item?.job?.id ??
    item?.job?.job_id ??
    null;

  // -------------------------------------
  // FILTER SAVED JOBS AND REMOVE DUPLICATES
  // -------------------------------------

  const savedSet = new Set(
    savedIds.map(String)
  );

  const seenIds = new Set();

  const savedJobs = allJobs.filter((item) => {
    const id = getJobId(item);

    if (id == null) return false;

    const key = String(id);

    if (!savedSet.has(key)) return false;

    if (seenIds.has(key)) return false;

    seenIds.add(key);

    return true;
  });

  // -------------------------------------
  // UI
  // -------------------------------------

  return (
    <>
      <PageHeading
        eyebrow="YOUR SHORTLIST"
        title="Saved opportunities."
        subtitle="A shortlist stored in this browser for quick access during your job search."
      />

      {/* SAVED JOB SUMMARY */}

      <div className="section-title">

        <div>
          <div className="eyebrow">
            YOUR COLLECTION
          </div>

          <h2>
            {savedJobs.length}{' '}
            {savedJobs.length === 1
              ? 'saved role'
              : 'saved roles'}
          </h2>
        </div>

        <div className="count-label">
          <Bookmark size={15} />
          {savedJobs.length} saved
        </div>

      </div>

      {/* SAVED JOB CARDS */}

      {savedJobs.length > 0 ? (

        <div className="jobs-grid">

          {savedJobs.map((item) => {
            const id = getJobId(item);

            return (
              <JobCard
                key={String(id)}
                item={item}
                onOpen={onOpenJob}
                onSave={onSave}
                saved={true}
              />
            );
          })}

        </div>

      ) : (

        <EmptyState
          icon={BriefcaseBusiness}
          title="Your shortlist starts here"
          description="Save a role from your recommendations or job search and it will appear here."
          action={
            <button
              type="button"
              className="btn btn-secondary"
              onClick={() =>
                window.dispatchEvent(
                  new CustomEvent('careerpilot:navigate', {
                    detail: 'explore',
                  })
                )
              }
            >
              <Bookmark size={16} />
              Explore opportunities
            </button>
          }
        />

      )}

    </>
  );
}
