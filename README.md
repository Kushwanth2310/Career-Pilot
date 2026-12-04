# CareerPilot — AI Career Intelligence Agent

CareerPilot is an AI-powered career intelligence platform designed to help candidates understand their professional profiles, discover relevant job opportunities, evaluate skill alignment, and make informed career decisions.

It combines resume intelligence, job matching, personalized recommendations, career analytics, and an AI career assistant in one platform.

## Key Features

- **Candidate Profile Management:** Maintain candidate information, skills, experience, and career preferences.
- **AI Resume Parsing:** Upload resumes and extract structured candidate information and skills.
- **Job Discovery:** Explore and search job opportunities using relevant filters.
- **Intelligent Job Matching:** Evaluate job compatibility using candidate skills, preferences, and job requirements.
- **Personalized Recommendations:** Receive job recommendations with match scores and explanations.
- **Career Analytics:** Understand job-match distributions, skill demand, and recommendation insights.
- **AI Career Assistant:** Interact with a conversational assistant for profile-related and career queries.
- **Floating Assistant:** Access the career assistant from across the application.

## Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React 19, Vite |
| Styling | Tailwind CSS 4, Custom CSS |
| Routing | React Router |
| Charts | Recharts |
| Icons | Lucide React |
| Backend | Python, FastAPI |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Validation | Pydantic |
| AI / LLM | Ollama |
| Retrieval | BM25, Dense Retrieval, Hybrid Retrieval |
| Resume Processing | PyMuPDF |
| API Communication | HTTPX |

## System Architecture

```text
                  CAREERPILOT
                       |
          +------------+------------+
          |                         |
       FRONTEND                  BACKEND
     React + Vite                FastAPI
          |                         |
          |                    API Routes
          |                         |
          |          +--------------+--------------+
          |          |              |              |
          |      Candidates      Resumes          Jobs
          |          |              |              |
          |          +--------------+--------------+
          |                         |
          |                 Recommendation Engine
          |                         |
          |                 Matching & Analytics
          |                         |
          |                  AI Assistant
          |                         |
          |              Hybrid Retrieval System
          |                  /          \
          |                BM25        Dense Search
          |                  \          /
          |               Ollama / LLM
          |                         |
          +-------------------------+
                                    |
                              PostgreSQL
```

## Project Structure

```text
CareerPilot/
│
├── backend/
│   ├── app/
│   │   ├── data/
│   │   ├── routes/
│   │   │   ├── candidates.py
│   │   │   ├── resumes.py
│   │   │   ├── jobs.py
│   │   │   ├── recommendations.py
│   │   │   └── assistant.py
│   │   │
│   │   ├── services/
│   │   │   ├── assistant_service.py
│   │   │   ├── candidate_matcher.py
│   │   │   ├── bm25_retrieval.py
│   │   │   ├── dense_retrieval.py
│   │   │   ├── hybrid_retrieval.py
│   │   │   ├── embedding_service.py
│   │   │   ├── resume_parser.py
│   │   │   └── match_explainer.py
│   │   │
│   │   ├── database.py
│   │   ├── models.py
│   │   ├── schemas.py
│   │   └── main.py
│   │
│   ├── requirements.txt
│   └── test_skill_normalizer.py
│
├── frontend/
│   ├── public/
│   └── src/
│       ├── api/
│       ├── assets/
│       ├── components/
│       │   ├── FloatingAssistant.jsx
│       │   ├── Layout.jsx
│       │   └── UI.jsx
│       │
│       ├── pages/
│       │   ├── Dashboard.jsx
│       │   ├── Explore.jsx
│       │   ├── Profile.jsx
│       │   ├── Saved.jsx
│       │   ├── Analytics.jsx
│       │   └── Assistant.jsx
│       │
│       ├── App.jsx
│       ├── App.css
│       └── main.jsx
│
└── README.md
```

## Getting Started

### Prerequisites

Install the following:

- Python 3.12 or compatible version
- Node.js and npm
- PostgreSQL
- Ollama
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/Kushwanth2310/Career-Pilot.git
cd Career-Pilot
```

### 2. Backend Setup

Navigate to the backend:

```bash
cd backend
```

Create and activate a virtual environment:

**Windows PowerShell**

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### 3. Environment Configuration

Create a `.env` file inside the `backend` directory.

Configure the following variables:

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=careerpilot
DB_USER=your_database_user
DB_PASSWORD=your_database_password

OLLAMA_URL=http://localhost:11434

SECRET_KEY=your_secure_secret_key
```

Replace the database credentials with your local PostgreSQL configuration.

**Important:** Never commit `.env` files, passwords, API keys, or other secrets.

### 4. Database Setup

Create a PostgreSQL database matching the configured `DB_NAME`.

Ensure PostgreSQL is running before starting the backend.

### 5. Start the Backend

From the `backend` directory:

```bash
uvicorn app.main:app --reload
```

Backend:

`http://127.0.0.1:8000`

API documentation:

`http://127.0.0.1:8000/docs`

Health check:

`http://127.0.0.1:8000/health`

### 6. Configure Ollama

Install and start Ollama.

Ensure the configured local LLM and embedding models are available and running as required by the application services.

Default Ollama endpoint:

`http://localhost:11434`

### 7. Frontend Setup

Open another terminal:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Start the development server:

```bash
npm run dev
```

Frontend:

`http://localhost:5173`

## Application Modules

| Module | Description |
|---|---|
| Dashboard | Overview of candidate career intelligence |
| Profile | Candidate profile and skill information |
| Explore | Job discovery and search |
| Saved | Saved job opportunities |
| Analytics | Job-match and skill insights |
| Assistant | Conversational AI career assistance |

## Future Enhancements

- Advanced resume evaluation and feedback.
- More sophisticated job-ranking algorithms.
- Improved recommendation explainability.
- Expanded career analytics and skill-gap analysis.
- Production deployment and monitoring.
- Automated testing and performance optimization.

## Author

**Thanmaya Charitha**

GitHub: [@Kushwanth2310](https://github.com/Kushwanth2310)

## License

This project is currently maintained as a personal project. Licensing terms can be added when the project is prepared for public distribution.
