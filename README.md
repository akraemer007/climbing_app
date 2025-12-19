# Climbing Route Tracker

A personal climbing route tracking application for logging climbs at a climbing gym with ~200 numbered ropes.

## Tech Stack

- **Backend**: Flask 3.0+
- **Database**: PostgreSQL (SQLite for local development)
- **Deployment**: Render.com
- **Target Platform**: Mobile web

## Development Status

**Current Phase**: Phase 1 - Project Setup & Infrastructure ✅

See `docs/IMPLEMENTATION_ROADMAP.md` for full development plan.

## Local Development Setup

### Prerequisites

- Python 3.11+
- pip
- Virtual environment tool

### Installation

1. **Create and activate virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables:**
   ```bash
   cp .env.example .env
   # Edit .env and set your SECRET_KEY if desired
   ```

4. **Run the development server:**
   ```bash
   python wsgi.py
   ```

5. **Visit the app:**
   Open http://localhost:5000 in your browser

### Using Flask CLI

```bash
export FLASK_APP=wsgi.py
export FLASK_ENV=development

# Run the server
flask run

# Access Flask shell (useful for database operations in later phases)
flask shell
```

## Project Structure

```
climbing_app/
├── app/
│   ├── __init__.py           # Flask app factory
│   ├── models.py             # Database models (Phase 2)
│   ├── forms.py              # WTForms (Phase 3+)
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── auth.py           # Authentication routes
│   │   └── main.py           # Main app routes
│   ├── templates/            # Jinja2 templates
│   └── static/               # CSS, JS, images
├── migrations/               # Database migrations (Phase 2)
├── config.py                 # Configuration
├── wsgi.py                   # WSGI entry point
├── requirements.txt          # Dependencies
├── render.yaml               # Render deployment config
└── docs/                     # Documentation
    ├── climbing_tracker_prd.md
    ├── TECHNICAL_SPEC.md
    └── IMPLEMENTATION_ROADMAP.md
```

## Next Steps

1. **Phase 2**: Database Models & Migrations
   - Create User, Route, Attempt, and UserRoute models
   - Initialize Flask-Migrate
   - Create initial migration

2. **Phase 3**: Authentication
   - Implement login/logout
   - User registration
   - Protected routes

See `docs/IMPLEMENTATION_ROADMAP.md` for detailed next steps.

## Deployment to Render

1. **Push to GitHub:**
   ```bash
   git init
   git add .
   git commit -m "Phase 1: Initial project setup"
   git branch -M main
   git remote add origin <your-github-repo-url>
   git push -u origin main
   ```

2. **Connect to Render:**
   - Create new account at render.com
   - Click "New +" → "Blueprint"
   - Connect your GitHub repository
   - Render will automatically detect `render.yaml` and set up both the web service and PostgreSQL database

3. **Environment Variables:**
   Render will automatically set:
   - `DATABASE_URL` (from PostgreSQL service)
   - `SECRET_KEY` (auto-generated)
   - `FLASK_ENV=production`

## License

Personal project - All rights reserved
