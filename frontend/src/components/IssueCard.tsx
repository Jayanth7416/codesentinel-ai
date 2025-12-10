import { useState } from 'react';
import type { ReviewIssue } from '../types';
import SeverityBadge from './SeverityBadge';
import CategoryBadge from './CategoryBadge';

interface IssueCardProps {
  issue: ReviewIssue;
}

export default function IssueCard({ issue }: IssueCardProps) {
  const [expanded, setExpanded] = useState(false);

  return (
    <div className="bg-white dark:bg-gray-800 rounded-lg border border-gray-200 dark:border-gray-700 overflow-hidden">
      <button
        onClick={() => setExpanded(!expanded)}
        className="w-full p-4 text-left hover:bg-gray-50 dark:hover:bg-gray-750 transition-colors"
      >
        <div className="flex items-start justify-between gap-4">
          <div className="flex-1 min-w-0">
            <div className="flex items-center gap-2 flex-wrap">
              <SeverityBadge severity={issue.severity} size="sm" />
              <CategoryBadge category={issue.category} />
            </div>
            <h4 className="mt-2 font-medium text-gray-900 dark:text-white">
              {issue.title}
            </h4>
            {issue.file_path && (
              <p className="mt-1 text-sm text-gray-500 dark:text-gray-400 font-mono truncate">
                {issue.file_path}
                {issue.line_start && (
                  <span className="text-gray-400">
                    :{issue.line_start}
                    {issue.line_end && issue.line_end !== issue.line_start && `-${issue.line_end}`}
                  </span>
                )}
              </p>
            )}
          </div>
          <svg
            className={`w-5 h-5 text-gray-400 transition-transform ${
              expanded ? 'rotate-180' : ''
            }`}
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M19 9l-7 7-7-7"
            />
          </svg>
        </div>
      </button>

      {expanded && (
        <div className="px-4 pb-4 border-t border-gray-100 dark:border-gray-700">
          <div className="mt-4 space-y-4">
            <div>
              <h5 className="text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
                Description
              </h5>
              <p className="text-sm text-gray-600 dark:text-gray-400">
                {issue.description}
              </p>
            </div>

            {issue.suggestion && (
              <div>
                <h5 className="text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
                  Suggestion
                </h5>
                <p className="text-sm text-gray-600 dark:text-gray-400">
                  {issue.suggestion}
                </p>
              </div>
            )}

            {issue.code_snippet && (
              <div>
                <h5 className="text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
                  Code
                </h5>
                <pre className="text-sm overflow-x-auto">
                  <code>{issue.code_snippet}</code>
                </pre>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
