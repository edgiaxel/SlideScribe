# SlideScribe

**Turn lecture slides and recordings into editable study notes with source references.**

SlideScribe is an AI-assisted lecture companion that synthesizes PDF slides and audio recordings into editable notes, quizzes, and flashcards.

The citation list comes from extracted page numbers and transcript timestamps. Generated note text is not independently checked against the source, so reviewers should verify it before relying on it.

---

## Application Screenshots

Screenshots show synthetic interface data. They do not represent real lecture sources or verified model output.

Captured from automated browser smoke tests running Google Chrome:

| Workspace Home | Note Editor & Grounded Citations |
| :---: | :---: |
| ![Workspace Home](artifacts/screenshots/01_home.png) | ![Note Editor](artifacts/screenshots/02_note_editor.png) |

| Import Materials & Extraction | Study Companion (Quiz & Flashcards) |
| :---: | :---: |
| ![Import Materials](artifacts/screenshots/03_import_materials.png) | ![Study Mode](artifacts/screenshots/04_study.png) |

| Profile & Settings |
| :---: |
| ![Settings Modal](artifacts/screenshots/05_settings_modal.png) |

---

## Status & Features

### Implemented Features

- **Unified Editorial Shell**: Persistent sidebar with collapsible workspaces, note listings, view switcher, and a warm editorial theme (`Literata` serif, `Manrope` sans).
- **Workspace & Note Organization**:
  - Three-dots context menus on workspaces: Rename workspace and cascading delete (removes all notes in workspace).
  - Three-dots context menus on notes: Inline rename and delete.
  - Profile Settings modal to customize display name, role, and initials.
- **Rich-Text Note Editor**:
  - Tiptap rich-text editor supporting headings, lists, blockquotes, and formatting.
  - Automatic debounced autosave with real-time status indicators (`Saved`, `Saving...`, `Save error`).
  - Metadata header displaying reading time, word count, citation count, and a one-click "Copy Note" button.
  - Side drawer displaying grounded citations linked to specific slides and audio segments.
- **Lecture Material Extraction**:
  - PDF slide processing with page-by-page text extraction (`pypdf`) preserving slide numbers.
  - Audio transcription via `faster-whisper` (`base` model on CPU/CUDA) with timestamped segments.
  - Validation enforcing 100MB file size limits and automatic temporary file cleanup.
- **Source-Linked Note Generation (Gemma)**:
  - Local LLM inference using Ollama with `gemma3:4b`.
  - The prompt asks for notes linked to source material. The API returns citation metadata derived from extracted pages and transcript segments; it does not verify every claim in generated prose.
- **Study Mode**:
  - Generates multiple-choice quiz questions with instant answer validation and source references.
  - Generates interactive flashcards with 3D flip card animations and card-by-card navigation.
  - **Prompt & Depth Controls**: Toggle between Standard (3-4 questions) and In-Depth (5-6+ questions), with an optional custom focus prompt to target specific topics or formulas.
- **Database Persistence**:
  - Optional MongoDB Atlas persistence via `motor`; without `MONGODB_URI`, notes, processing jobs, and study sets stay in process memory and disappear when the backend restarts.
  - The `/api/health` database fields report configuration, not a verified database connection.
- **Automated Verification**:
  - Backend tests cover API health, note CRUD, workspace operations, file processing, citations, CORS, and study-set caching. Provider-dependent paths use synthetic responses.
  - The optional live Ollama test requires `RUN_LIVE_OLLAMA_TESTS=1`, a running server, and a downloaded model.
  - The browser smoke script requires a running backend and frontend. Its screenshot output does not verify provider behavior or citation accuracy.

### Planned Features (Roadmap)

- [ ] Cloud deployment on Render / Vercel.
- [ ] Direct PowerPoint (`.pptx`) binary file parsing.
- [ ] Spaced repetition scheduling and long-term mastery analytics.
- [ ] Real-time collaborative note editing.

---

## Technology Stack

| Layer | Component | Technology |
|---|---|---|
| **Frontend** | Framework & Bundler | React 19, TypeScript, Vite |
| | Rich-Text Editor | Tiptap (`@tiptap/react`, `@tiptap/starter-kit`) |
| | Styling & Icons | Tailwind CSS v4, Lucide React |
| **Backend** | API Framework | Python 3.12+, FastAPI, Uvicorn |
| | Database & Persistence | MongoDB Atlas (via `motor` async driver) |
| | PDF Extraction | `pypdf` |
| | Audio Transcription | `faster-whisper` (CTranslate2) |
| | Local LLM Inference | Ollama (`gemma3:4b`) |
| **Testing** | Unit & Integration | `pytest`, `httpx`, `anyio` |
| | Browser Smoke Testing | Google Chrome via Chrome DevTools Protocol (`websockets`, `httpx`) |

---

## Getting Started

### Prerequisites

- **Node.js**: v18+ (tested on Node v20+)
- **Python**: 3.12+ (tested on Python 3.14)
- **Ollama**: Installed and running locally with the `gemma3:4b` model:
  ```bash
  ollama run gemma3:4b
  ```
- **MongoDB** (Optional): A connection string. If omitted, the application uses process-local in-memory storage.
- **Google Chrome**: (Optional, for running browser smoke tests).

---

### Installation & Local Setup

#### 1. Clone Repository

```bash
git clone git@github.com-personal:edgiaxel/SlideScribe.git
cd SlideScribe
```

#### 2. Backend Setup

```bash
cd backend

# Create and activate virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment variables
cp ../.env.example .env
```

Edit `backend/.env` with your settings (placeholders shown below):

```ini
# Server Settings
HOST=127.0.0.1
PORT=8000
CORS_ALLOWED_ORIGINS=http://localhost:5173,http://127.0.0.1:5173

# MongoDB Atlas (leave empty to use local memory fallback)
MONGODB_URI=mongodb+srv://<username>:<password>@cluster0.mongodb.net/slidescribe?retryWrites=true&w=majority
MONGODB_DB_NAME=slidescribe

# Processing & Transcription Settings
WHISPER_MODEL_SIZE=base
WHISPER_DEVICE=cpu
WHISPER_COMPUTE_TYPE=int8
MAX_FILE_SIZE_BYTES=104857600

# Gemma / Ollama Inference Settings
OLLAMA_BASE_URL=http://localhost:11434
GEMMA_MODEL=gemma3:4b
LLM_TIMEOUT_SECONDS=60
MAX_INPUT_CHARS_PER_PROMPT=12000
```

Start the FastAPI backend:

```bash
.venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

Verify backend health:

```bash
curl http://localhost:8000/api/health
```

Expected output:
```json
{
  "status": "healthy",
  "database": "local_memory",
  "mongodb_configured": false,
  "whisper": {
    "model_size": "base",
    "device": "cpu",
    "compute_type": "int8"
  }
}
```

#### 3. Frontend Setup

In a separate terminal:

```bash
cd frontend

# Install npm dependencies
npm install

# Start Vite dev server
npm run dev
```

The frontend application will be live at:
[http://localhost:5173](http://localhost:5173)

---

## Verification & Testing

### Backend Automated Tests

Install the development dependencies, then run deterministic tests. The default suite does not call Ollama or MongoDB:

```bash
cd backend
pip install -r requirements-dev.txt
PYTHONPATH=. .venv/bin/pytest tests/ -v
```

### Frontend Type Check & Production Build

```bash
cd frontend
npm run build
```

### Browser Smoke Test

The repository includes a self-contained browser smoke test (`scripts/browser_smoke_test.py`) that launches Google Chrome headlessly, exercises the live application via Chrome DevTools Protocol, verifies note editing and autosave, and captures screenshots to `artifacts/screenshots/`:

```bash
# Ensure both backend (:8000) and frontend (:5173) are running, then:
backend/.venv/bin/python3 scripts/browser_smoke_test.py
```

---

## Project Structure

```text
SlideScribe/
├── artifacts/
│   └── screenshots/         # Automated browser smoke test captures
├── backend/
│   ├── app/
│   │   ├── config.py        # Environment variables & runtime constants
│   │   ├── extractors.py    # PDF (pypdf) & audio (faster-whisper) extraction
│   │   ├── generator.py     # Grounded Gemma synthesis & study question generation
│   │   ├── main.py          # FastAPI application routes & middleware
│   │   ├── models.py        # Pydantic schemas for notes, sources & study sets
│   │   └── storage.py       # MongoDB Atlas persistence & memory fallback
│   ├── tests/               # Pytest test suite
│   ├── requirements.txt     # Python dependencies
│   └── .env                 # Backend environment secrets (excluded from Git)
├── frontend/
│   ├── src/
│   │   ├── api/             # Frontend HTTP client (notesApi.ts)
│   │   ├── components/      # UI Views (Home, NoteEditor, Import, Study, Sidebar)
│   │   ├── App.tsx          # Root application component & state router
│   │   └── types.ts         # TypeScript data interfaces
│   ├── package.json         # Frontend dependencies & scripts
│   └── vite.config.ts       # Vite bundler configuration
├── scripts/
│   └── browser_smoke_test.py# CDP-based automated Chrome smoke testing
├── .env.example             # Safe template with placeholder configuration
├── .gitignore               # Strict exclusion of secrets, build outputs & caches
├── AGENTS.md                # Development rules and workflow guidelines
├── PROJECT_BRIEF.md         # Architecture, design tokens & product milestones
└── README.md                # Project documentation
```

---

## Known Limitations

1. **Local Inference Speed**: Running `faster-whisper` and `gemma3:4b` on CPU can take 15–25 seconds for large PDFs or audio files. GPU acceleration (CUDA) is supported via `WHISPER_DEVICE=cuda` when available.
2. **Slide Format**: Currently supports PDF presentations natively. PowerPoint `.pptx` presentations must be exported to PDF before importing.
3. **Deployment**: The default backend binds to `127.0.0.1`. Public deployment is not ready: API routes have no authentication, and changing `HOST` does not add access control.

## Data Handling and Access

- Every API route is unauthenticated. CORS limits browser origins; it does not restrict direct API clients. Keep the backend on a trusted local machine until authentication and authorization exist.
- PDF text and audio transcripts are sent to the Ollama service at `OLLAMA_BASE_URL` for note and study generation. The default URL is local; setting a remote URL sends extracted source text to that host.
- MongoDB stores notes, extracted source materials in processing-job records, and generated study sets. The current storage code does not configure retention or TTL cleanup for those records.
- Without MongoDB configuration, those records remain in process memory and are lost when the backend restarts.
- Upload size is checked per file after the request body has been read. There is no aggregate limit for a multi-file request.
- Temporary upload files are removed in the processing route's `finally` block. Provider failures and interrupted process shutdowns were not tested for cleanup.
- Keep `.env` private. Do not put provider credentials in frontend variables or screenshots.

---

## License

The project license has not yet been specified. Licensing information will be added once finalized.
