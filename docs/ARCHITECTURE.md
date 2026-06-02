# Technical Architecture Document
**Project Name:** Job Search AI Agent
**Version:** 1.0

## 1. System Architecture Overview
The system is built on a standard Client-Server architecture, utilizing a decoupled Frontend and Backend structure. The backend orchestrates a multi-agent AI pipeline using the `agno` framework and OpenAI's GPT models.

### High-Level Flow:
1. **Client (Browser):** Submits a PDF to the Flask server via REST API and opens a Server-Sent Events (SSE) connection to listen for execution logs.
2. **Server (Flask):** Saves the file, spawns the AI agent as a background subprocess (with unbuffered I/O), and pipes the `stdout` to the SSE stream.
3. **Agent (Agno + OpenAI):** Performs PDF extraction, external web scraping, LLM-driven synthesis, and HTML generation.
4. **Output:** The final static HTML file is saved to the disk and served back to the client upon completion.

## 2. Component Details

### 2.1. Frontend Layer
- **Tech Stack:** Vanilla HTML5, CSS3 (Custom properties, Flexbox/Grid, Glassmorphism), ES6 JavaScript.
- **Responsibilities:** 
  - Manage Drag-and-Drop file uploads.
  - Handle asynchronous `fetch` requests to `/upload`.
  - Maintain the `EventSource` connection for real-time terminal logging.
  - DOM manipulation to toggle the "View Results" button upon stream completion.

### 2.2. Backend Layer (Web Server)
- **Tech Stack:** Python 3, Flask, Werkzeug.
- **Responsibilities:**
  - `POST /upload`: Securely saves the uploaded file to `backend/input/resume.pdf`.
  - `GET /run-agent`: Executes `JobSearchAgent.py` using `subprocess.Popen([sys.executable, '-u', script_path])`. The `-u` flag is critical to bypass standard Python I/O buffering, allowing real-time SSE streaming.
  - `GET /results`: Serves the generated `job_search_results.html` file safely to avoid browser `file://` protocol restrictions.

### 2.3. Core Agent Logic (`JobSearchAgent.py`)
- **Tech Stack:** `agno`, `openai` (gpt-4o), `PyMuPDF` (fitz), `requests`, `beautifulsoup4`.
- **Workflow:**
  1. **Data Ingestion:** `read_pdf()` extracts raw text from the resume.
  2. **Custom Tooling:** `web_search()` bypasses standard fragile DuckDuckGo APIs by sending direct HTTP POST requests to `html.duckduckgo.com` and parsing the DOM using BeautifulSoup. This ensures high availability and avoids rate-limiting/DNS failures.
  3. **Phase 1 (Research Agent):** Ingests the parsed resume and instructions (`prompts/agent_prompt.txt`). It utilizes the `web_search` tool to iterate over the internet, scoring jobs, and outputting a structured Markdown/Text report.
  4. **Phase 2 (UI Agent):** Ingests the generated text report, the HTML template (`template.html`), and instructions (`prompts/htmlPrompt.txt`). It directly injects the LLM-generated data into the HTML DOM structure, outputting raw HTML code.

## 3. Data Flow Diagram
```text
[User Browser] --(Upload PDF)--> [Flask /upload] --> Saves to backend/input/resume.pdf
[User Browser] --(SSE Request)-> [Flask /run-agent] --> Spawns Subprocess (JobSearchAgent.py)
                                                                 |
   +-------------------------------------------------------------+
   |
   +--> 1. Extracts PDF text.
   +--> 2. Agent searches web (HTTP POST to DuckDuckGo).
   +--> 3. Agent calls OpenAI GPT-4o with prompt & data.
   +--> 4. Generates text report -> backend/output/job_search_results.txt
   +--> 5. UI Agent calls GPT-4o to map text to template.html
   +--> 6. Generates final HTML -> backend/output/job_search_results.html
   |
[Subprocess stdout] --(Streamed via SSE)--> [User Browser Terminal]
```

## 4. Security & Error Handling
- **Environment Variables:** API keys are securely managed via `.env` files and `python-dotenv`, ensuring they are never hardcoded.
- **Dependency Isolation:** The subprocess explicitly calls `sys.executable` to guarantee it runs within the activated virtual environment, preventing global package conflicts.
