<div align="center">

# 🛡️ CodeSentinel AI

### AI-Powered Code Review Agent

[![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-61DAFB?style=for-the-badge&logo=react&logoColor=black)](https://reactjs.org/)
[![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?style=for-the-badge&logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-38B2AC?style=for-the-badge&logo=tailwind-css&logoColor=white)](https://tailwindcss.com/)
[![Claude AI](https://img.shields.io/badge/Claude_AI-6B4FBB?style=for-the-badge&logo=anthropic&logoColor=white)](https://anthropic.com/)

*Intelligent code analysis for GitHub Pull Requests powered by Claude AI*

[Features](#-features) • [Demo](#-demo) • [Installation](#-installation) • [Usage](#-usage) • [API](#-api-reference) • [Architecture](#-architecture)

---

</div>

## ✨ Features

<table>
<tr>
<td width="50%">

### 🔒 Security Analysis
- SQL Injection detection
- XSS vulnerability scanning
- Hardcoded secrets identification
- Authentication/Authorization issues

</td>
<td width="50%">

### 🐛 Bug Detection
- Null pointer risks
- Off-by-one errors
- Race conditions
- Logic errors & edge cases

</td>
</tr>
<tr>
<td width="50%">

### ⚡ Performance Insights
- N+1 query detection
- Memory leak identification
- Inefficient algorithm flagging
- Caching opportunities

</td>
<td width="50%">

### 📋 Code Quality
- Naming conventions
- Complexity analysis
- DRY violation detection
- Best practices enforcement

</td>
</tr>
</table>

## 🎯 Demo

### Dashboard Overview
The main dashboard provides a quick overview of your code review activity with statistics and recent reviews.

```
┌─────────────────────────────────────────────────────────────────┐
│  📊 Dashboard                                                    │
├─────────────┬─────────────┬─────────────┬─────────────┬─────────┤
│ Total       │ Avg Score   │ Issues      │ Avg Time    │         │
│ Reviews     │             │ Found       │             │         │
│    12       │    78.5     │    47       │   45s       │         │
├─────────────┴─────────────┴─────────────┴─────────────┴─────────┤
│                                                                  │
│  Recent Reviews                                                  │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │ 🟢 85  feat: Add user authentication       owner/repo #42  │ │
│  │ 🟡 67  fix: Memory leak in worker          owner/repo #41  │ │
│  │ 🔴 34  refactor: Database queries          owner/repo #40  │ │
│  └────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
```

## 🚀 Installation

### Prerequisites

- Python 3.11+
- Node.js 18+
- GitHub Personal Access Token
- Anthropic API Key

### Quick Start

```bash
# Clone the repository
git clone https://github.com/yourusername/codesentinel-ai.git
cd codesentinel-ai

# Backend setup
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your API keys

# Frontend setup
cd ../frontend
npm install
```

### Environment Variables

Create a `.env` file in the `backend` directory:

```env
GITHUB_TOKEN=your_github_personal_access_token
ANTHROPIC_API_KEY=your_anthropic_api_key
DATABASE_URL=sqlite+aiosqlite:///./codesentinel.db
DEBUG=false
```

## 💻 Usage

### Running Locally

**Terminal 1 - Backend:**
```bash
cd backend
source venv/bin/activate
uvicorn app.main:app --reload --port 8000
```

**Terminal 2 - Frontend:**
```bash
cd frontend
npm run dev
```

**Access the application:**
| Service | URL |
|---------|-----|
| 🌐 Frontend | http://localhost:5173 |
| 🔧 Backend API | http://localhost:8000 |
| 📚 API Docs | http://localhost:8000/docs |

### Using Docker

```bash
# Set environment variables
export GITHUB_TOKEN=your_token
export ANTHROPIC_API_KEY=your_key

# Run with Docker Compose
docker-compose up --build
```

## 📖 API Reference

### Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/v1/reviews` | Create a new code review |
| `GET` | `/api/v1/reviews` | List all reviews (paginated) |
| `GET` | `/api/v1/reviews/{id}` | Get review details |
| `GET` | `/api/v1/reviews/stats` | Get aggregate statistics |
| `GET` | `/api/v1/health` | Health check |

### Create Review

```bash
curl -X POST http://localhost:8000/api/v1/reviews \
  -H "Content-Type: application/json" \
  -d '{"repo_url": "https://github.com/owner/repo/pull/123"}'
```

### Response Example

```json
{
  "id": 1,
  "overall_score": 78,
  "summary": "Generally well-written code with minor improvements needed.",
  "issues": [
    {
      "severity": "medium",
      "category": "security",
      "title": "Potential SQL injection",
      "file_path": "src/db/queries.py",
      "line_start": 42,
      "suggestion": "Use parameterized queries instead of string formatting"
    }
  ]
}
```

## 🏗️ Architecture

```
codesentinel-ai/
├── 📁 backend/                 # FastAPI Backend
│   ├── 📁 app/
│   │   ├── 📁 api/v1/         # REST API endpoints
│   │   ├── 📁 models/         # SQLAlchemy models
│   │   ├── 📁 schemas/        # Pydantic schemas
│   │   ├── 📁 services/       # Business logic
│   │   │   ├── github_service.py   # GitHub API integration
│   │   │   ├── ai_service.py       # Claude AI integration
│   │   │   └── review_service.py   # Review orchestration
│   │   └── main.py            # FastAPI application
│   └── requirements.txt
│
├── 📁 frontend/               # React + TypeScript
│   ├── 📁 src/
│   │   ├── 📁 components/     # Reusable UI components
│   │   ├── 📁 pages/          # Page components
│   │   ├── 📁 services/       # API client
│   │   ├── 📁 hooks/          # Custom React hooks
│   │   └── 📁 types/          # TypeScript interfaces
│   └── package.json
│
├── docker-compose.yml         # Docker deployment
├── Makefile                   # Development commands
└── README.md
```

## 🎨 Severity Levels

| Level | Color | Description |
|-------|-------|-------------|
| 🔴 **Critical** | Red | Security vulnerabilities, data loss risks |
| 🟠 **High** | Orange | Bugs likely to cause failures |
| 🟡 **Medium** | Yellow | Code quality issues |
| 🔵 **Low** | Blue | Style/convention issues |
| ⚪ **Info** | Gray | Suggestions and improvements |

## 🛠️ Tech Stack

<table>
<tr>
<th>Backend</th>
<th>Frontend</th>
<th>AI/ML</th>
</tr>
<tr>
<td>

- FastAPI
- SQLAlchemy (Async)
- Pydantic v2
- SQLite
- httpx

</td>
<td>

- React 19
- TypeScript
- Tailwind CSS 4
- Vite
- React Router

</td>
<td>

- Claude AI (Sonnet)
- Anthropic SDK
- GitHub API

</td>
</tr>
</table>

## 📊 Analysis Categories

| Category | Description |
|----------|-------------|
| 🔒 Security | SQL injection, XSS, secrets, auth issues |
| ⚡ Performance | N+1 queries, memory leaks, algorithms |
| 🐛 Bug | Null pointers, off-by-one, race conditions |
| 🎨 Style | Naming, formatting, conventions |
| 🔧 Maintainability | Complexity, DRY, abstractions |
| 📝 Documentation | Comments, docstrings, README |
| 🧪 Testing | Test coverage, assertions, mocks |
| ✅ Best Practice | Error handling, logging, patterns |

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

<div align="center">

**Built with ❤️ by [Jayanth Kumar](https://github.com/Jayanth7416)**

*Powered by Claude AI*

</div>
