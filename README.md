# CareerPath

### AI-Powered Internship & Early-Career Application Assistant

CareerPath is a web application designed to help university students and recent graduates find relevant internships and entry-level job opportunities.

The platform combines AI-assisted career guidance, explainable job matching, skill evidence analysis, CV management and application tracking. It also provides companies with tools to publish opportunities and review applicants.

The initial target market is Germany.

## Main Features

### Student Features

- Registration and authentication
- Personal profile and skill management
- Opportunity search and filtering
- AI-powered opportunity recommendations
- Explainable job matching
- Skill Evidence Map
- What-If Skill Simulator
- AI-generated career guidance and CV suggestions
- Basic CV builder and PDF export
- Existing CV upload
- Internal and external application tracking

### Company Features

- Company registration and authentication
- Company profile management
- Creating, editing and closing opportunities
- Defining required and preferred skills
- Reviewing applicants and matching results
- Viewing supporting skill evidence
- Downloading submitted CVs
- Updating application statuses

### Administrator Features

- Manually adding external opportunities
- Closing listings

## Key Features

### Skill Evidence Map

The Skill Evidence Map connects job requirements with supporting information from a candidate's profile, such as academic projects, certificates and GitHub repositories.

The system distinguishes between evidence-supported skills, self-reported skills and missing profile information.

Supporting evidence is not treated as independent verification of expertise.

### What-If Skill Simulator

The simulator allows students to explore how hypothetical skill additions could affect their matching results without modifying their actual profiles.

Users can compare their original match score with a simulated score and identify relevant areas for improvement.

### AI Career Guidance

CareerPath integrates two external AI services:

- Google Gemini — gemini-3.5-flash-lite
- Groq — openai/gpt-oss-20b

Gemini acts as the primary provider. If it fails, the system attempts to use Groq. A local rule-based fallback is available if both providers fail or the user does not permit external AI processing.

AI-generated suggestions are advisory and require user review.

## Matching Methodology

The matching system combines structured skill matching with natural language processing.

The final match score consists of:

- 85% weighted skill alignment
- 15% TF-IDF cosine text similarity

Required skills receive greater weighting than preferred skills of equal importance. Supporting evidence also contributes to the assessment.

The match score represents profile alignment with job requirements, not the probability of being hired.

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | React.js, Vite, CSS |
| Backend | Python, FastAPI |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Database migrations | Alembic |
| Data validation | Pydantic |
| Authentication | JWT |
| AI and NLP | Gemini, Groq, scikit-learn |
| PDF processing | ReportLab, pypdf |
| Testing | unittest, ESLint |
| Version control | Git and GitHub |

## Project Structure

```text
AI-Internship-Assistant/
├── backend/
│   ├── migrations/
│   ├── ai_prompts.py
│   ├── ai_service.py
│   ├── auth.py
│   ├── career.py
│   ├── career_schemas.py
│   ├── create_admin.py
│   ├── cv.py
│   ├── database.py
│   ├── main.py
│   ├── matching.py
│   ├── models.py
│   ├── schemas.py
│   ├── security.py
│   ├── seed.py
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── public/
│   ├── src/
│   └── package.json
├── docs/
│   └── requirements.md
├── tests/
│   ├── test_ai_service.py
│   └── test_matching.py
├── alembic.ini
├── .gitignore
└── README.md
```

## Installation and Setup

### Prerequisites

- Python
- Node.js and npm
- PostgreSQL
- Git

### Backend Setup

Create and activate a Python virtual environment:

```powershell
python -m venv backend/.venv
.\backend\.venv\Scripts\Activate.ps1
```

Install the required dependencies:

```powershell
python -m pip install -r backend/requirements.txt
```

Create a PostgreSQL database named `careerpath_db`.

For a fresh installation, create a `.env` file inside the backend directory using `.env.example` as a reference.

Configure the database credentials and JWT secret. Gemini and Groq API keys are required only for external AI guidance.

Apply database migrations:

```powershell
python -m alembic upgrade head
```

Populate the initial skills catalogue:

```powershell
python backend/seed.py
```

Start the backend server:

```powershell
python -m uvicorn main:app --app-dir backend
```

Backend API documentation:

http://127.0.0.1:8000/docs

### Frontend Setup

Open a separate terminal:

```powershell
cd frontend
npm ci
npm run dev
```

Frontend application:

http://localhost:5173

### Administrator Account

An administrator account can be created from the project root using:

```powershell
python backend/create_admin.py
```

## Testing

The project includes automated tests for the matching algorithm and AI fallback mechanism, together with manual application workflow tests.

Run the backend tests from the project root:

```powershell
$env:PYTHONPATH = "backend"
python -m unittest discover -s tests -v
```

Run frontend checks:

```powershell
cd frontend
npm run lint
npm run build
```

Manual testing includes student and company workflows, skill evidence, hypothetical skill simulation, AI guidance, PDF generation, internal application submission and application status updates.

## Security and Privacy

The application uses password hashing, JWT authentication and role-based access controls.

External AI processing requires user permission. External AI providers receive a limited skill summary rather than the student's complete CV or personal contact details.

API keys, database credentials and private CV files are excluded from version control.

The application is an academic prototype and has not undergone a comprehensive production security or privacy assessment.

## Limitations and Future Development

The current version uses synthetic profiles and opportunities for testing.

Potential future improvements include:

- Automated job data integration
- Automatic CV parsing
- Consent-based candidate discovery
- Company-to-student application invitations
- Extended CV templates
- More advanced matching evaluation
- International market expansion
- Production deployment

## Author

Ilayda Ray

BEng Software Engineering

GISMA University of Applied Sciences
