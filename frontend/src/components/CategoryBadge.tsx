import type { IssueCategory } from '../types';

interface CategoryBadgeProps {
  category: IssueCategory;
}

const categoryLabels: Record<IssueCategory, string> = {
  security: 'Security',
  performance: 'Performance',
  bug: 'Bug',
  style: 'Style',
  maintainability: 'Maintainability',
  documentation: 'Documentation',
  testing: 'Testing',
  best_practice: 'Best Practice',
};

export default function CategoryBadge({ category }: CategoryBadgeProps) {
  return (
    <span className="inline-flex items-center px-2 py-0.5 rounded text-xs font-medium bg-gray-100 text-gray-600 dark:bg-gray-700 dark:text-gray-300">
      {categoryLabels[category]}
    </span>
  );
}
