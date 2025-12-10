import { Link } from 'react-router-dom';
import type { Review } from '../types';
import StatusBadge from './StatusBadge';
import ScoreCircle from './ScoreCircle';

interface ReviewCardProps {
  review: Review;
}

function formatDate(dateString: string): string {
  const date = new Date(dateString);
  return date.toLocaleDateString('en-US', {
    month: 'short',
    day: 'numeric',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  });
}

function formatDuration(ms: number): string {
  if (ms < 1000) return `${ms}ms`;
  const seconds = Math.floor(ms / 1000);
  if (seconds < 60) return `${seconds}s`;
  const minutes = Math.floor(seconds / 60);
  const remainingSeconds = seconds % 60;
  return `${minutes}m ${remainingSeconds}s`;
}

export default function ReviewCard({ review }: ReviewCardProps) {
  return (
    <Link
      to={`/review/${review.id}`}
      className="block bg-white dark:bg-gray-800 rounded-xl shadow-sm border border-gray-200 dark:border-gray-700 p-6 hover:shadow-md hover:border-blue-300 dark:hover:border-blue-700 transition-all"
    >
      <div className="flex items-start gap-4">
        {/* Score */}
        <div className="flex-shrink-0">
          {review.overall_score !== null ? (
            <ScoreCircle score={review.overall_score} size="sm" />
          ) : (
            <div className="w-[60px] h-[60px] rounded-full bg-gray-100 dark:bg-gray-700 flex items-center justify-center">
              <span className="text-gray-400 text-sm">--</span>
            </div>
          )}
        </div>

        {/* Content */}
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 mb-1">
            <StatusBadge status={review.status} />
            {review.issue_count > 0 && (
              <span className="text-xs text-gray-500 dark:text-gray-400">
                {review.issue_count} issue{review.issue_count !== 1 ? 's' : ''}
              </span>
            )}
          </div>

          <h3 className="font-medium text-gray-900 dark:text-white truncate">
            {review.pr_title || `PR #${review.pr_number}`}
          </h3>

          <p className="text-sm text-gray-500 dark:text-gray-400 mt-1">
            {review.repo_owner}/{review.repo_name} #{review.pr_number}
          </p>

          <div className="flex items-center gap-4 mt-3 text-xs text-gray-400 dark:text-gray-500">
            {review.pr_author && (
              <span className="flex items-center gap-1">
                <svg className="w-3.5 h-3.5" fill="currentColor" viewBox="0 0 20 20">
                  <path fillRule="evenodd" d="M10 9a3 3 0 100-6 3 3 0 000 6zm-7 9a7 7 0 1114 0H3z" clipRule="evenodd" />
                </svg>
                {review.pr_author}
              </span>
            )}
            <span className="flex items-center gap-1">
              <svg className="w-3.5 h-3.5" fill="currentColor" viewBox="0 0 20 20">
                <path fillRule="evenodd" d="M6 2a1 1 0 00-1 1v1H4a2 2 0 00-2 2v10a2 2 0 002 2h12a2 2 0 002-2V6a2 2 0 00-2-2h-1V3a1 1 0 10-2 0v1H7V3a1 1 0 00-1-1zm0 5a1 1 0 000 2h8a1 1 0 100-2H6z" clipRule="evenodd" />
              </svg>
              {formatDate(review.created_at)}
            </span>
            {review.review_time_ms && (
              <span className="flex items-center gap-1">
                <svg className="w-3.5 h-3.5" fill="currentColor" viewBox="0 0 20 20">
                  <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm1-12a1 1 0 10-2 0v4a1 1 0 00.293.707l2.828 2.829a1 1 0 101.415-1.415L11 9.586V6z" clipRule="evenodd" />
                </svg>
                {formatDuration(review.review_time_ms)}
              </span>
            )}
          </div>
        </div>

        {/* Arrow */}
        <div className="flex-shrink-0 text-gray-300 dark:text-gray-600">
          <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
          </svg>
        </div>
      </div>
    </Link>
  );
}
