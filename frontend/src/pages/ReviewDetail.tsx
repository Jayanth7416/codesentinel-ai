import { useParams, Link } from 'react-router-dom';
import { useReviewDetail } from '../hooks/useReviews';
import {
  Loading,
  ScoreCircle,
  StatusBadge,
  IssueCard,
  EmptyState,
} from '../components';
import type { IssueSeverity, ReviewIssue } from '../types';

function formatDate(dateString: string): string {
  return new Date(dateString).toLocaleDateString('en-US', {
    month: 'long',
    day: 'numeric',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  });
}

function formatDuration(ms: number): string {
  const seconds = Math.floor(ms / 1000);
  if (seconds < 60) return `${seconds} seconds`;
  const minutes = Math.floor(seconds / 60);
  return `${minutes}m ${seconds % 60}s`;
}

function ExternalLinkIcon() {
  return (
    <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
      <path
        strokeLinecap="round"
        strokeLinejoin="round"
        strokeWidth={2}
        d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14"
      />
    </svg>
  );
}

const severityOrder: IssueSeverity[] = ['critical', 'high', 'medium', 'low', 'info'];

function groupIssuesBySeverity(issues: ReviewIssue[]): Record<IssueSeverity, ReviewIssue[]> {
  const grouped: Record<IssueSeverity, ReviewIssue[]> = {
    critical: [],
    high: [],
    medium: [],
    low: [],
    info: [],
  };

  issues.forEach((issue) => {
    grouped[issue.severity].push(issue);
  });

  return grouped;
}

export default function ReviewDetail() {
  const { id } = useParams<{ id: string }>();
  const { review, loading, error } = useReviewDetail(id ? parseInt(id) : null);

  if (loading) {
    return <Loading text="Loading review details..." fullScreen />;
  }

  if (error || !review) {
    return (
      <div className="p-8">
        <EmptyState
          title="Review not found"
          description={error || 'The requested review could not be found.'}
          actionLabel="Back to Dashboard"
          actionPath="/"
        />
      </div>
    );
  }

  const groupedIssues = groupIssuesBySeverity(review.issues);

  return (
    <div className="p-8">
      {/* Back button */}
      <Link
        to="/"
        className="inline-flex items-center gap-2 text-gray-500 dark:text-gray-400 hover:text-gray-700 dark:hover:text-gray-200 mb-6"
      >
        <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7" />
        </svg>
        Back to Dashboard
      </Link>

      {/* Header */}
      <div className="bg-white dark:bg-gray-800 rounded-xl shadow-sm border border-gray-200 dark:border-gray-700 p-6 mb-6">
        <div className="flex items-start justify-between gap-6">
          <div className="flex-1">
            <div className="flex items-center gap-3 mb-2">
              <StatusBadge status={review.status} />
              <a
                href={review.pr_url}
                target="_blank"
                rel="noopener noreferrer"
                className="inline-flex items-center gap-1 text-sm text-blue-600 dark:text-blue-400 hover:underline"
              >
                View on GitHub
                <ExternalLinkIcon />
              </a>
            </div>

            <h1 className="text-2xl font-bold text-gray-900 dark:text-white mb-2">
              {review.pr_title || `PR #${review.pr_number}`}
            </h1>

            <p className="text-gray-500 dark:text-gray-400">
              {review.repo_owner}/{review.repo_name} #{review.pr_number}
            </p>

            <div className="flex flex-wrap items-center gap-x-6 gap-y-2 mt-4 text-sm text-gray-500 dark:text-gray-400">
              {review.pr_author && (
                <span className="flex items-center gap-1">
                  <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
                    <path fillRule="evenodd" d="M10 9a3 3 0 100-6 3 3 0 000 6zm-7 9a7 7 0 1114 0H3z" clipRule="evenodd" />
                  </svg>
                  {review.pr_author}
                </span>
              )}
              {review.base_branch && review.head_branch && (
                <span className="flex items-center gap-1 font-mono text-xs">
                  <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
                    <path fillRule="evenodd" d="M7.293 14.707a1 1 0 010-1.414L10.586 10 7.293 6.707a1 1 0 011.414-1.414l4 4a1 1 0 010 1.414l-4 4a1 1 0 01-1.414 0z" clipRule="evenodd" />
                  </svg>
                  {review.head_branch} → {review.base_branch}
                </span>
              )}
              <span className="flex items-center gap-1">
                <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
                  <path fillRule="evenodd" d="M6 2a1 1 0 00-1 1v1H4a2 2 0 00-2 2v10a2 2 0 002 2h12a2 2 0 002-2V6a2 2 0 00-2-2h-1V3a1 1 0 10-2 0v1H7V3a1 1 0 00-1-1zm0 5a1 1 0 000 2h8a1 1 0 100-2H6z" clipRule="evenodd" />
                </svg>
                {formatDate(review.created_at)}
              </span>
            </div>
          </div>

          {/* Score */}
          {review.overall_score !== null && (
            <div className="flex-shrink-0 text-center">
              <ScoreCircle score={review.overall_score} size="lg" />
              <p className="mt-2 text-sm text-gray-500 dark:text-gray-400">Overall Score</p>
            </div>
          )}
        </div>

        {/* Stats row */}
        <div className="flex items-center gap-6 mt-6 pt-6 border-t border-gray-200 dark:border-gray-700">
          <div className="text-center">
            <p className="text-2xl font-bold text-gray-900 dark:text-white">
              {review.files_analyzed}
            </p>
            <p className="text-sm text-gray-500 dark:text-gray-400">Files</p>
          </div>
          <div className="text-center">
            <p className="text-2xl font-bold text-gray-900 dark:text-white">
              {review.lines_reviewed}
            </p>
            <p className="text-sm text-gray-500 dark:text-gray-400">Lines</p>
          </div>
          <div className="text-center">
            <p className="text-2xl font-bold text-gray-900 dark:text-white">
              {review.issues.length}
            </p>
            <p className="text-sm text-gray-500 dark:text-gray-400">Issues</p>
          </div>
          {review.review_time_ms && (
            <div className="text-center">
              <p className="text-2xl font-bold text-gray-900 dark:text-white">
                {formatDuration(review.review_time_ms)}
              </p>
              <p className="text-sm text-gray-500 dark:text-gray-400">Review Time</p>
            </div>
          )}
        </div>
      </div>

      {/* Error message for failed reviews */}
      {review.status === 'failed' && review.error_message && (
        <div className="bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-xl p-6 mb-6">
          <h2 className="text-lg font-semibold text-red-800 dark:text-red-200 mb-2">
            Review Failed
          </h2>
          <p className="text-red-700 dark:text-red-300">{review.error_message}</p>
        </div>
      )}

      {/* Summary */}
      {review.summary && (
        <div className="bg-white dark:bg-gray-800 rounded-xl shadow-sm border border-gray-200 dark:border-gray-700 p-6 mb-6">
          <h2 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">Summary</h2>
          <p className="text-gray-600 dark:text-gray-300">{review.summary}</p>

          {/* Key Findings */}
          {review.key_findings && review.key_findings.length > 0 && (
            <div className="mt-6">
              <h3 className="text-sm font-medium text-gray-700 dark:text-gray-300 mb-3">
                Key Findings
              </h3>
              <ul className="space-y-2">
                {review.key_findings.map((finding, index) => (
                  <li key={index} className="flex items-start gap-2 text-sm text-gray-600 dark:text-gray-400">
                    <svg className="w-5 h-5 text-blue-500 flex-shrink-0 mt-0.5" fill="currentColor" viewBox="0 0 20 20">
                      <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd" />
                    </svg>
                    {finding}
                  </li>
                ))}
              </ul>
            </div>
          )}

          {/* Recommendations */}
          {review.recommendations && review.recommendations.length > 0 && (
            <div className="mt-6">
              <h3 className="text-sm font-medium text-gray-700 dark:text-gray-300 mb-3">
                Recommendations
              </h3>
              <ul className="space-y-2">
                {review.recommendations.map((rec, index) => (
                  <li key={index} className="flex items-start gap-2 text-sm text-gray-600 dark:text-gray-400">
                    <svg className="w-5 h-5 text-green-500 flex-shrink-0 mt-0.5" fill="currentColor" viewBox="0 0 20 20">
                      <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm1-11a1 1 0 10-2 0v3.586L7.707 9.293a1 1 0 00-1.414 1.414l3 3a1 1 0 001.414 0l3-3a1 1 0 00-1.414-1.414L11 10.586V7z" clipRule="evenodd" />
                    </svg>
                    {rec}
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}

      {/* Issues */}
      <div className="bg-white dark:bg-gray-800 rounded-xl shadow-sm border border-gray-200 dark:border-gray-700 p-6">
        <h2 className="text-lg font-semibold text-gray-900 dark:text-white mb-6">
          Issues ({review.issues.length})
        </h2>

        {review.issues.length === 0 ? (
          <div className="text-center py-8">
            <svg className="w-12 h-12 text-green-500 mx-auto mb-4" fill="currentColor" viewBox="0 0 20 20">
              <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd" />
            </svg>
            <p className="text-gray-600 dark:text-gray-300 font-medium">No issues found!</p>
            <p className="text-sm text-gray-500 dark:text-gray-400 mt-1">
              This PR looks good to go.
            </p>
          </div>
        ) : (
          <div className="space-y-8">
            {severityOrder.map((severity) => {
              const issues = groupedIssues[severity];
              if (issues.length === 0) return null;

              return (
                <div key={severity}>
                  <h3 className="text-sm font-medium text-gray-500 dark:text-gray-400 uppercase tracking-wider mb-4">
                    {severity} ({issues.length})
                  </h3>
                  <div className="space-y-3">
                    {issues.map((issue) => (
                      <IssueCard key={issue.id} issue={issue} />
                    ))}
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
}
