
import React from 'react';

import {
  Search,
  SlidersHorizontal,
  X,
  RotateCcw,
} from 'lucide-react';

import {
  PageHeading,
  JobCard,
  EmptyState,
} from '../components/UI';

import { asArray } from '../api/client';

export default function Explore({
  recommendations,
  jobs,
  loading,
  onSearch,
  onOpenJob,
  onSave,
  savedIds = [],
}) {
  // -------------------------------------
  // SEARCH FILTER STATE
  // -------------------------------------

  const [query, setQuery] = React.useState('');
  const [location, setLocation] = React.useState('');
  const [mode, setMode] = React.useState('');
  const [minimumSalary, setMinimumSalary] = React.useState('');
  const [maximumSalary, setMaximumSalary] = React.useState('');

  const [source, setSource] = React.useState('recommended');
  const [showFilters, setShowFilters] = React.useState(false);
  const [searchError, setSearchError] = React.useState('');

  // -------------------------------------
  // DATA
  // -------------------------------------

  const recommendationList = asArray(
    recommendations?.recommendations
  );

  const searchList = asArray(jobs);

  const list =
    source === 'recommended'
      ? recommendationList
      : searchList;

  // -------------------------------------
  // SEARCH SUBMISSION
  // -------------------------------------

  const submit = async (event) => {
    event.preventDefault();

    setSearchError('');

    if (
      minimumSalary &&
      maximumSalary &&
      Number(minimumSalary) > Number(maximumSalary)
    ) {
      setSearchError(
        'Minimum salary cannot exceed maximum salary.'
      );
      return;
    }

    const params = {
      q: query.trim(),
      location: location.trim(),
      work_mode: mode,
      limit: 50,
      offset: 0,
    };

    if (minimumSalary !== '') {
      params.minimum_salary = Number(minimumSalary);
    }

    if (maximumSalary !== '') {
      params.maximum_salary = Number(maximumSalary);
    }

    try {
      setSource('search');
      await onSearch?.(params);
    } catch (error) {
      setSearchError(
        error.message || 'Unable to search jobs.'
      );
    }
  };

  // -------------------------------------
  // RESET FILTERS
  // -------------------------------------

  const resetFilters = () => {
    setQuery('');
    setLocation('');
    setMode('');
    setMinimumSalary('');
    setMaximumSalary('');
    setSearchError('');
  };

  // -------------------------------------
  // RECOMMENDATIONS
  // -------------------------------------

  const handleShowRecommendations = () => {
    setSource('recommended');
    setSearchError('');
  };

  // -------------------------------------
  // SAVED JOB CHECK
  // -------------------------------------

  const isSaved = (item) => {
    const id =
      item?.job_id ??
      item?.id ??
      item?.job?.id ??
      item?.job?.job_id;

    return (
      id != null &&
      savedIds.map(String).includes(String(id))
    );
  };

  // -------------------------------------
  // UI
  // -------------------------------------

  return (
    <>
      <PageHeading
        eyebrow="OPPORTUNITY DISCOVERY"
        title="Find your next role."
        subtitle="Search the job catalogue or explore roles scored by your candidate-matching engine."
      />

      {/* SEARCH PANEL */}

      <form
        className="search-panel"
        onSubmit={submit}
      >
        <label className="search-input">
          <Search size={18} />

          <input
            value={query}
            onChange={(event) =>
              setQuery(event.target.value)
            }
            placeholder="Job title, company, or skill"
          />
        </label>

        <label className="search-input">
          <input
            value={location}
            onChange={(event) =>
              setLocation(event.target.value)
            }
            placeholder="Location"
          />
        </label>

        <select
          value={mode}
          onChange={(event) =>
            setMode(event.target.value)
          }
          aria-label="Work mode"
        >
          <option value="">Any work mode</option>
          <option value="Remote">Remote</option>
          <option value="Hybrid">Hybrid</option>
          <option value="On-site">On-site</option>
        </select>

        <button
          type="submit"
          className="btn btn-primary"
          disabled={loading}
        >
          <Search size={16} />
          Search jobs
        </button>
      </form>

      {/* ADVANCED FILTER TOGGLE */}

      <div className="filter-toggle-row">
        <button
          type="button"
          className="text-btn"
          onClick={() =>
            setShowFilters((previous) => !previous)
          }
        >
          <SlidersHorizontal size={16} />

          {showFilters
            ? 'Hide advanced filters'
            : 'Advanced filters'}
        </button>

        <button
          type="button"
          className="text-btn"
          onClick={resetFilters}
        >
          <RotateCcw size={14} />
          Reset filters
        </button>
      </div>

      {/* ADVANCED SALARY FILTERS */}

      {showFilters && (
        <div className="search-panel advanced-filter-panel">

          <label>
            <span>Minimum salary (₹)</span>

            <input
              type="number"
              min="0"
              value={minimumSalary}
              onChange={(event) =>
                setMinimumSalary(event.target.value)
              }
              placeholder="e.g. 800000"
            />
          </label>

          <label>
            <span>Maximum salary (₹)</span>

            <input
              type="number"
              min="0"
              value={maximumSalary}
              onChange={(event) =>
                setMaximumSalary(event.target.value)
              }
              placeholder="e.g. 1500000"
            />
          </label>

        </div>
      )}

      {/* VALIDATION MESSAGE */}

      {searchError && (
        <div className="notice notice-error">
          <X size={16} />
          <span>{searchError}</span>
        </div>
      )}

      {/* RESULTS HEADER */}

      <div className="section-title explore-title">

        <div>
          <div className="eyebrow">
            {source === 'recommended'
              ? 'PERSONALISED MATCHES'
              : 'JOB SEARCH RESULTS'}
          </div>

          <h2>
            {source === 'recommended'
              ? 'Recommended for you'
              : 'Search results'}
          </h2>

          <p>
            {source === 'recommended'
              ? `${recommendationList.length} personalised opportunities`
              : `${searchList.length} jobs found`}
          </p>
        </div>

        <div className="segmented">

          <button
            type="button"
            className={
              source === 'recommended'
                ? 'selected'
                : ''
            }
            onClick={handleShowRecommendations}
          >
            For you
          </button>

          <button
            type="button"
            className={
              source === 'search'
                ? 'selected'
                : ''
            }
            onClick={() => setSource('search')}
          >
            Search results
          </button>

        </div>
      </div>

      {/* JOB RESULTS */}

      {loading ? (
        <div className="loading-line">
          Finding opportunities…
        </div>
      ) : list.length > 0 ? (

        <div className="jobs-grid">

          {list.map((item, index) => {
            const id =
              item?.job_id ??
              item?.id ??
              item?.job?.id ??
              index;

            return (
              <JobCard
                key={id}
                item={item}
                onOpen={onOpenJob}
                onSave={onSave}
                saved={isSaved(item)}
              />
            );
          })}

        </div>

      ) : (

        <EmptyState
          icon={Search}
          title="No roles to show"
          description="Try another search, adjust your filters, or return to your personalised recommendations."
          action={
            <button
              type="button"
              className="btn btn-secondary"
              onClick={handleShowRecommendations}
            >
              Show recommendations
            </button>
          }
        />

      )}

    </>
  );
}
