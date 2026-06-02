# Git Project Structure
This document lists the files and directories that should be tracked in Git, as well as those that must be ignored.

## 1. `.gitignore` Configuration
Before uploading to Git, it is critical to create a `.gitignore` file in the root directory to prevent uploading sensitive data, environment configurations, and temporary generated files.

**Create a `.gitignore` file with the following contents:**
```text
# Environments
venv/
.env

# MacOS
.DS_Store

# Python Cache
__pycache__/
*.pyc

# Project Specific Data
backend/input/*
!backend/input/.gitkeep

backend/output/*
!backend/output/.gitkeep
```
*(Note: Create empty `.gitkeep` files in `backend/input/` and `backend/output/` so Git tracks the directory structures without tracking the actual resumes and generated HTML files).*

## 2. Tracked File Hierarchy
The following is the exact hierarchy of files that **should** be uploaded to your Git repository:

```text
jobSearchAgent/
├── .gitignore                 # Defines untracked files
├── README.md                  # (Optional but recommended)
├── LLM_CONTEXT.md             # AI Context documentation
├── requirements.txt           # Python dependencies
├── start_server.sh            # Startup shell script
│
├── docs/                      # Documentation folder
│   ├── PRD.md
│   ├── ARCHITECTURE.md
│   ├── LOCAL_SETUP.md
│   ├── PRODUCTION_SETUP.md
│   └── GIT_STRUCTURE.md
│
├── backend/                   # Python Backend logic
│   ├── app.py                 # Flask Server
│   ├── JobSearchAgent.py      # Core Agent Script
│   ├── template.html          # Base UI Template for agent output
│   ├── prompts/               # System instructions
│   │   ├── agent_prompt.txt
│   │   └── htmlPrompt.txt
│   ├── input/
│   │   └── .gitkeep           # Ensures the directory exists for uploads
│   └── output/
│       └── .gitkeep           # Ensures the directory exists for results
│
└── frontend/                  # Web Interface Assets
    ├── templates/
    │   └── index.html         # Web HTML structure
    └── static/
        ├── css/
        │   └── style.css      # CSS styling
        └── js/
            └── main.js        # Client-side JavaScript
```
