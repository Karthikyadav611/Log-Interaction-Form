# AI CRM - HCP Interaction Logger

AI-powered CRM system for healthcare field teams to log and manage HCP interactions through:

- Structured form input
- AI chat input powered by LangGraph + Groq

This repository contains:

- A React frontend with Redux Toolkit
- A FastAPI backend with LangGraph agent orchestration
- SQLAlchemy persistence with SQLite for local development

## Tech Stack

### Frontend

- React
- Redux Toolkit
- Axios
- Plain CSS
- Vite

### Backend

- FastAPI
- LangGraph
- Groq API (`gemma2-9b-it`)
- SQLAlchemy ORM
- SQLite for local development

## Project Structure

```text
.
├── backend
│   ├── app
│   │   ├── core
│   │   ├── db
│   │   ├── routes
│   │   ├── schemas
│   │   ├── services
│   │   ├── tools
│   │   ├── utils
│   │   └── main.py
│   ├── .env.example
│   └── requirements.txt
├── src
│   ├── app
│   ├── components
│   ├── features
│   ├── pages
│   ├── styles
│   ├── App.jsx
│   └── main.jsx
├── index.html
├── package.json
└── vite.config.js
```

## Features

- Modern dashboard UI for HCP interaction logging
- AI chat assistant that supports:
  - `log`
  - `edit`
  - `fetch`
  - `suggest`
  - `search`
- Structured interaction form with:
  - doctor name
  - date
  - time
  - interaction type
  - attendees
  - sentiment
  - product
  - notes
  - outcome
- Interaction history list with refresh support
- Automatic LLM-generated summaries for logged interactions

## Frontend Setup

From the project root:

```powershell
npm.cmd install
npm.cmd run dev
```

Frontend runs on:

```text
http://localhost:5173
```

## Backend Setup

From the `backend` folder:

```powershell
py -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Update `.env` with your real Groq API key:

```env
GROQ_API_KEY=your_groq_api_key_here
DATABASE_URL=sqlite:///./hcp_crm.db
APP_NAME=Healthcare HCP Interaction Logger
DEBUG=true
ALLOWED_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
```

Start the API:

```powershell
uvicorn app.main:app --reload
```

Backend runs on:

```text
http://localhost:8000
```

## API Endpoints

- `POST /log-form`
- `POST /chat`
- `GET /interactions`
- `PUT /interaction/{id}`
- `GET /health`

## Example Chat Prompts

### Log

```text
Met Dr. Rao at 10:30 AM for a meeting, discussed insulin therapy, attendees were Nurse Anita and Rep John, sentiment was positive, outcome was interested and asked for a follow-up next week.
```

### Fetch

```text
Fetch all interactions
```

### Search

```text
Search for Dr. Rao
```

### Suggest

```text
Suggest next action for Dr. Rao
```

### Edit

```text
Change product to insulin for interaction 2
```

## Notes

- The backend auto-upgrades the local SQLite schema for the additional interaction fields used by the form.
- Existing records remain compatible even if they were created before the new fields were added.
- The UI uses the `Inter` font from Google Fonts.

## Production Considerations

- Replace SQLite with PostgreSQL via `DATABASE_URL`
- Add Alembic migrations
- Add authentication and authorization
- Add structured logging and monitoring
- Add automated tests for routes, tools, and agent flows

## License

Internal project / assessment use unless you choose to add a specific license.
