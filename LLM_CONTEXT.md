# Job Search AI Agent - Project Context

This document describes the requirements, codebase, project structure, and key achievements of the Job Search AI Agent project. It is designed to provide immediate context to any LLM reading this repository.

## 1. Project Overview
The **Job Search AI Agent** is an automated pipeline that acts as a personalized career counselor and job search assistant. It reads a user's resume (PDF), performs real-time internet research to find highly relevant, recent job openings, ranks them based on fit, and formulates application strategies including tailored cover letters. 

The system utilizes a dual-agent workflow:
1. **Research Agent**: Scrapes the web and generates a detailed, structured text report of job matches.
2. **UI Generation Agent**: Maps the text report data into a beautiful, interactive HTML dashboard using a predefined template.

## 2. Technical Stack & Requirements
- **Language**: Python 3
- **Backend Framework**: `Flask` (Web Server), `agno` (Agentic framework)
- **Frontend Stack**: Vanilla HTML/CSS/JS with Server-Sent Events (SSE)
- **LLM**: OpenAI (`gpt-4o`)
- **Dependencies**: 
  - `Flask`: Web server and routing.
  - `PyMuPDF`: PDF parsing.
  - `requests` & `beautifulsoup4`: Web scraping.
  - `python-dotenv`: Environment variable management.

## 3. Project Structure
The project is strictly separated into frontend and backend layers:
```text
jobSearchAgent/
├── backend/
│   ├── app.py                 # Flask server handling UI and SSE streams
│   ├── JobSearchAgent.py      # Core agent logic executed as a subprocess
│   ├── prompts/               # System prompts (agent_prompt.txt, htmlPrompt.txt)
│   ├── input/                 # Contains uploaded resume.pdf
│   ├── output/                # Contains generated text report and HTML dashboard
│   └── template.html          # HTML dashboard template injected by the UI Agent
├── frontend/
│   ├── templates/
│   │   └── index.html         # Premium glassmorphic Web UI
│   └── static/
│       ├── css/style.css      # Custom UI Styling
│       └── js/main.js         # File upload logic and SSE connection handling
├── requirements.txt           # Python dependencies
├── .env                       # API keys (OPENAI_API_KEY)
├── start_server.sh            # Convenience script to activate venv and run app.py
└── LLM_CONTEXT.md             # This document
```

## 4. Core Workflow
1. **Web UI Upload**: User uploads their PDF resume via the Flask web interface (`index.html`). `app.py` saves it to `backend/input/resume.pdf`.
2. **Subprocess Execution**: The user clicks "Launch AI Agent". The frontend initiates a Server-Sent Event (SSE) connection to `/run-agent`. The backend runs `JobSearchAgent.py` as an unbuffered subprocess, streaming its `stdout` back to the browser in real-time.
3. **Research Phase (`JobSearchAgent.py`)**: Uses `PyMuPDF` to parse the resume, runs a custom web search tool via DuckDuckGo, and employs an Agno Agent to find, score (85+), and categorize 15 high-quality jobs. Outputs to `backend/output/job_search_results.txt`.
4. **HTML Generation Phase**: A second Agno Agent reads `prompts/htmlPrompt.txt` and strictly maps the text report into `backend/template.html`, generating the final dashboard at `backend/output/job_search_results.html`.
5. **UI Completion**: The SSE stream closes, and the frontend dynamically displays a "View Results" button, routing the user to the generated dashboard.

## 5. Key Achievements & Features
- **Modern Web Interface**: Built a premium, glassmorphic UI using standard HTML/CSS/JS, eliminating the need for CLI interaction.
- **Real-Time Streaming**: Implemented Server-Sent Events (SSE) and unbuffered subprocess execution (`sys.executable, '-u'`) to securely stream live console logs directly to a web terminal.
- **Resilient Tooling**: Replaced fragile pre-built search tools with a robust custom web scraper to guarantee network stability.
- **Strict HTML Formatting**: Overcame LLM truncation issues by heavily tuning the `htmlPrompt.txt` to enforce a 1:1 mapping of jobs to UI cards without breaking the CSS.
- **Interactive Cover Letters**: The HTML output features interactive "Cover Letter" toggle buttons for each job card.
- **Clean Architecture**: Follows best practices by strictly segregating backend logic, data layers, and frontend assets.
