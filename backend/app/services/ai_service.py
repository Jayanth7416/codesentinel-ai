import json
import re
from dataclasses import dataclass, field
from typing import List, Optional
import anthropic
from app.config import get_settings
from app.services.github_service import PRMetadata, PRDiff


@dataclass
class AIIssue:
    """Individual issue identified by AI."""
    severity: str
    category: str
    file_path: Optional[str]
    line_start: Optional[int]
    line_end: Optional[int]
    title: str
    description: str
    suggestion: Optional[str]
    code_snippet: Optional[str] = None


@dataclass
class AIAnalysisResult:
    """Result of AI code analysis."""
    overall_score: int
    summary: str
    key_findings: List[str]
    recommendations: List[str]
    issues: List[AIIssue]


SYSTEM_PROMPT = """You are CodeSentinel, an expert AI code reviewer with deep knowledge of software engineering best practices, security vulnerabilities, performance optimization, and code quality standards.

Your task is to analyze GitHub Pull Request diffs and provide comprehensive, actionable code review feedback.

## Analysis Categories

1. **Security** - SQL injection, XSS, hardcoded secrets, authentication/authorization issues, insecure dependencies
2. **Bugs** - Null pointer risks, off-by-one errors, race conditions, logic errors, unhandled edge cases
3. **Performance** - N+1 queries, unnecessary loops, memory leaks, inefficient algorithms, missing caching opportunities
4. **Code Quality** - Poor naming, high complexity, DRY violations, dead code, unclear abstractions
5. **Best Practices** - Missing error handling, inadequate logging, insufficient documentation, missing tests

## Severity Levels

- **critical** - Security vulnerabilities, data loss risks, crashes in production
- **high** - Bugs likely to cause failures or significant issues
- **medium** - Code quality issues that should be addressed
- **low** - Style/convention issues, minor improvements
- **info** - Suggestions, observations, and potential enhancements

## Response Format

You MUST respond with valid JSON in exactly this format:

```json
{
  "overall_score": <number 0-100>,
  "summary": "<2-3 sentence summary of the PR quality>",
  "key_findings": ["<finding 1>", "<finding 2>", ...],
  "recommendations": ["<recommendation 1>", "<recommendation 2>", ...],
  "issues": [
    {
      "severity": "<critical|high|medium|low|info>",
      "category": "<security|performance|bug|style|maintainability|documentation|testing|best_practice>",
      "file_path": "<path/to/file.ext or null>",
      "line_start": <line number or null>,
      "line_end": <line number or null>,
      "title": "<brief issue title>",
      "description": "<detailed explanation of the issue>",
      "suggestion": "<specific fix or improvement>"
    }
  ]
}
```

## Scoring Guidelines

- 90-100: Excellent - Minor or no issues, follows best practices
- 75-89: Good - Some minor issues but generally well-written
- 60-74: Acceptable - Notable issues that should be addressed
- 40-59: Needs Work - Significant issues requiring attention
- 0-39: Poor - Critical issues or major problems

## Important Notes

- Focus on substantive issues, not nitpicking
- Provide specific, actionable suggestions
- Reference actual code from the diff when possible
- Consider the context and purpose of the changes
- Be constructive and professional in tone
- If the diff is too small or trivial, still provide helpful feedback
- Always return valid JSON - no markdown formatting around the JSON"""


class AIService:
    """Service for AI-powered code analysis using Claude."""

    def __init__(self):
        self.settings = get_settings()
        self.client = anthropic.Anthropic(api_key=self.settings.anthropic_api_key)

    def _build_user_prompt(self, metadata: PRMetadata, diff: PRDiff) -> str:
        """Build the user prompt with PR context and diff."""
        return f"""Please analyze the following GitHub Pull Request:

## PR Information
- **Repository**: {metadata.owner}/{metadata.repo}
- **PR Number**: #{metadata.number}
- **Title**: {metadata.title}
- **Author**: {metadata.author}
- **Base Branch**: {metadata.base_branch}
- **Head Branch**: {metadata.head_branch}
- **Files Changed**: {diff.files_changed}
- **Additions**: {diff.additions}
- **Deletions**: {diff.deletions}

## PR Description
{metadata.body or "No description provided."}

## Code Changes (Diff)
```diff
{diff.content}
```

Please analyze this PR and provide your review in the specified JSON format."""

    def _parse_response(self, response_text: str) -> AIAnalysisResult:
        """Parse Claude's response into structured result."""
        # Try to extract JSON from response
        json_match = re.search(r"```json\s*(.*?)\s*```", response_text, re.DOTALL)
        if json_match:
            json_str = json_match.group(1)
        else:
            # Try to find raw JSON
            json_str = response_text.strip()
            # Remove any leading/trailing text that's not JSON
            start_idx = json_str.find("{")
            end_idx = json_str.rfind("}") + 1
            if start_idx != -1 and end_idx > start_idx:
                json_str = json_str[start_idx:end_idx]

        try:
            data = json.loads(json_str)
        except json.JSONDecodeError as e:
            # Return a default result if parsing fails
            return AIAnalysisResult(
                overall_score=50,
                summary="Unable to parse AI response. The code review may be incomplete.",
                key_findings=["AI response parsing failed"],
                recommendations=["Please try again or review manually"],
                issues=[],
            )

        # Parse issues
        issues = []
        for issue_data in data.get("issues", []):
            issues.append(
                AIIssue(
                    severity=issue_data.get("severity", "info"),
                    category=issue_data.get("category", "best_practice"),
                    file_path=issue_data.get("file_path"),
                    line_start=issue_data.get("line_start"),
                    line_end=issue_data.get("line_end"),
                    title=issue_data.get("title", "Untitled Issue"),
                    description=issue_data.get("description", "No description"),
                    suggestion=issue_data.get("suggestion"),
                    code_snippet=issue_data.get("code_snippet"),
                )
            )

        return AIAnalysisResult(
            overall_score=data.get("overall_score", 50),
            summary=data.get("summary", "No summary provided."),
            key_findings=data.get("key_findings", []),
            recommendations=data.get("recommendations", []),
            issues=issues,
        )

    async def analyze_pr(self, metadata: PRMetadata, diff: PRDiff) -> AIAnalysisResult:
        """Analyze a PR using Claude AI."""
        user_prompt = self._build_user_prompt(metadata, diff)

        try:
            message = self.client.messages.create(
                model=self.settings.claude_model,
                max_tokens=4096,
                system=SYSTEM_PROMPT,
                messages=[{"role": "user", "content": user_prompt}],
            )

            response_text = message.content[0].text
            return self._parse_response(response_text)

        except anthropic.APIError as e:
            raise ValueError(f"Claude API error: {str(e)}")
        except Exception as e:
            raise ValueError(f"AI analysis failed: {str(e)}")
