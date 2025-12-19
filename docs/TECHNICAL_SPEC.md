# Technical Specification: Climbing Tracker

## Technology Stack

### Backend
- **Framework**: Flask 3.0+
- **Database**: PostgreSQL 15+
- **ORM**: SQLAlchemy 2.0+
- **Migrations**: Flask-Migrate (Alembic)
- **Forms**: Flask-WTF
- **Authentication**: Flask-Login

### Deployment
- **Platform**: Render.com
- **Database**: Render PostgreSQL
- **Deployment Method**: GitHub auto-deploy

## Project Structure

```
climbing-tracker/
├── app/
│   ├── __init__.py           # Flask app factory
│   ├── models.py             # SQLAlchemy models
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── auth.py           # Login/logout routes
│   │   ├── main.py           # Main app routes
│   │   └── api.py            # API endpoints if needed
│   ├── forms.py              # WTForms definitions
│   ├── templates/
│   │   ├── base.html
│   │   ├── auth/
│   │   │   └── login.html
│   │   ├── log.html
│   │   ├── routes.html
│   │   ├── route_detail.html
│   │   ├── recent.html
│   │   └── stats.html
│   └── static/
│       ├── css/
│       │   └── style.css
│       └── js/
│           └── main.js
├── migrations/               # Flask-Migrate migration files
├── config.py                 # Configuration classes
├── wsgi.py                   # WSGI entry point
├── requirements.txt          # Python dependencies
├── render.yaml               # Render deployment config
├── .gitignore
├── README.md
└── docs/
    ├── PRD.md                # Your product requirements doc
    └── TECHNICAL_SPEC.md     # This file
```

## Flask Best Practices

### 1. Application Factory Pattern
Use the application factory pattern in `app/__init__.py`:

```python
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager
from config import Config

db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    
    from app.routes import auth, main
    app.register_blueprint(auth.bp)
    app.register_blueprint(main.bp)
    
    return app
```

### 2. Configuration Management
Use `config.py` for environment-based configuration:

```python
import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL', '').replace(
        'postgres://', 'postgresql://', 1
    ) or 'sqlite:///dev.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
```

### 3. Database Models
- Use SQLAlchemy declarative base
- Include `__repr__` methods for debugging
- Use proper relationships and foreign keys
- Include timestamps (created_at, updated_at)

### 4. Blueprints
Organize routes into blueprints:
- `auth` blueprint for authentication
- `main` blueprint for main application routes

### 5. Forms
- Use Flask-WTF for CSRF protection
- Validate all user input
- Use custom validators where needed

### 6. Templates
- Use Jinja2 template inheritance
- Create base template with common elements
- Use template filters for formatting
- Include CSRF tokens in all forms

### 7. Security
- Hash passwords with werkzeug.security
- Use Flask-Login for session management
- CSRF protection on all forms
- Validate and sanitize all inputs
- Use parameterized queries (SQLAlchemy handles this)

## Database Schema

### Users Table
```sql
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(80) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Routes Table
```sql
CREATE TABLE routes (
    id SERIAL PRIMARY KEY,
    rope_number INTEGER NOT NULL CHECK (rope_number BETWEEN 1 AND 200),
    route_color VARCHAR(20) NOT NULL,
    rating VARCHAR(20) NOT NULL,
    set_date DATE NOT NULL,
    style TEXT[], -- PostgreSQL array for multi-select
    field_notes TEXT,
    archived BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_routes_rope_archived ON routes(rope_number, archived);
CREATE INDEX idx_routes_set_date ON routes(set_date);
```

### Attempts Table
```sql
CREATE TABLE attempts (
    id SERIAL PRIMARY KEY,
    route_id INTEGER NOT NULL REFERENCES routes(id) ON DELETE CASCADE,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    sent BOOLEAN NOT NULL,
    takes INTEGER NOT NULL CHECK (takes >= 0),
    attempt_date DATE NOT NULL,
    attempt_notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_attempts_route_user ON attempts(route_id, user_id);
CREATE INDEX idx_attempts_date ON attempts(attempt_date DESC);
```

### User Routes Table
```sql
CREATE TABLE user_routes (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    route_id INTEGER NOT NULL REFERENCES routes(id) ON DELETE CASCADE,
    is_project BOOLEAN DEFAULT FALSE,
    is_wishlist BOOLEAN DEFAULT FALSE,
    project_create_date DATE,
    wishlist_create_date DATE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(user_id, route_id),
    CHECK (NOT (is_project AND is_wishlist)) -- Mutually exclusive
);

CREATE INDEX idx_user_routes_user_project ON user_routes(user_id, is_project);
CREATE INDEX idx_user_routes_user_wishlist ON user_routes(user_id, is_wishlist);
```

## Render Deployment Configuration

### render.yaml
```yaml
services:
  - type: web
    name: climbing-tracker
    env: python
    region: oregon
    plan: free
    branch: main
    buildCommand: pip install -r requirements.txt
    startCommand: gunicorn wsgi:app
    envVars:
      - key: PYTHON_VERSION
        value: 3.11.0
      - key: DATABASE_URL
        fromDatabase:
          name: climbing-tracker-db
          property: connectionString
      - key: SECRET_KEY
        generateValue: true
      - key: FLASK_ENV
        value: production

databases:
  - name: climbing-tracker-db
    plan: free
    region: oregon
```

### requirements.txt
```
Flask==3.0.0
Flask-SQLAlchemy==3.1.1
Flask-Migrate==4.0.5
Flask-Login==0.6.3
Flask-WTF==1.2.1
psycopg2-binary==2.9.9
gunicorn==21.2.0
python-dotenv==1.0.0
email-validator==2.1.0
```

### wsgi.py
```python
from app import create_app, db
from app.models import User, Route, Attempt, UserRoute

app = create_app()

@app.shell_context_processor
def make_shell_context():
    return {'db': db, 'User': User, 'Route': Route, 
            'Attempt': Attempt, 'UserRoute': UserRoute}

if __name__ == '__main__':
    app.run()
```

## Development Workflow

### Initial Setup
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set environment variables
export FLASK_APP=wsgi.py
export FLASK_ENV=development

# Initialize database
flask db init
flask db migrate -m "Initial migration"
flask db upgrade

# Run development server
flask run
```

### Database Migrations
```bash
# Create a migration after model changes
flask db migrate -m "Description of changes"

# Review the migration file in migrations/versions/

# Apply the migration
flask db upgrade

# Rollback if needed
flask db downgrade
```

### Testing Locally with PostgreSQL
```bash
# Install PostgreSQL locally or use Docker
docker run --name postgres-climbing -e POSTGRES_PASSWORD=password -d -p 5432:5432 postgres:15

# Update .env or config
DATABASE_URL=postgresql://postgres:password@localhost:5432/climbing_tracker
```

## API Endpoints (RESTful Structure)

### Authentication
- `GET /login` - Login form
- `POST /login` - Process login
- `GET /logout` - Logout user

### Routes
- `GET /` or `/routes` - List all routes
- `GET /routes/<id>` - Route detail view
- `POST /routes` - Create new route
- `PUT /routes/<id>` - Update route
- `POST /routes/<id>/archive` - Archive route

### Attempts
- `POST /attempts` - Log new attempt
- `GET /recent` - Recent attempts view

### Quick Log
- `GET /log` - Quick log form
- `POST /log/route-search` - Search routes by rope number
- `POST /log/attempt` - Quick log an attempt

### Projects & Wishlists
- `POST /routes/<id>/toggle-project` - Toggle project status
- `POST /routes/<id>/add-wishlist` - Add to wishlist

## Mobile Responsiveness

### CSS Framework
Use a lightweight mobile-first CSS framework or custom CSS with:
- Responsive breakpoints
- Touch-friendly buttons (min 44x44px)
- Large, readable fonts (min 16px for inputs to prevent zoom on iOS)
- Sticky bottom navigation
- Floating action buttons

### Viewport Meta Tag
```html
<meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1, user-scalable=no">
```

### Mobile-Optimized Form Inputs
```html
<!-- Number input for rope number -->
<input type="number" inputmode="numeric" pattern="[0-9]*" min="1" max="200">

<!-- Date picker -->
<input type="date">

<!-- Toggle switch using checkbox -->
<input type="checkbox" class="toggle">
```

## Error Handling

### Application-Level Error Handlers
```python
@app.errorhandler(404)
def not_found_error(error):
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return render_template('500.html'), 500
```

### Form Validation
- Use WTForms validators
- Display errors clearly on mobile
- Prevent form submission with invalid data

## Performance Considerations

### Database Queries
- Use `db.session.query()` with proper joins
- Avoid N+1 queries (use eager loading with `joinedload`)
- Index frequently queried columns

### Caching
- Consider Flask-Caching for route lists if performance becomes an issue
- Cache static assets with proper headers

## Security Checklist

- [ ] CSRF protection enabled on all forms
- [ ] Passwords hashed with werkzeug.security
- [ ] SQL injection prevented (using SQLAlchemy ORM)
- [ ] XSS prevention (Jinja2 auto-escaping enabled)
- [ ] SECRET_KEY stored in environment variable
- [ ] Database URL stored in environment variable
- [ ] HTTPS enforced in production (Render provides this)
- [ ] Input validation on all forms
- [ ] Login required decorators on protected routes

## Monitoring & Logging

### Logging
```python
import logging
from logging.handlers import RotatingFileHandler

if not app.debug:
    file_handler = RotatingFileHandler('app.log', maxBytes=10240, backupCount=10)
    file_handler.setFormatter(logging.Formatter(
        '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
    ))
    file_handler.setLevel(logging.INFO)
    app.logger.addHandler(file_handler)
    app.logger.setLevel(logging.INFO)
    app.logger.info('Climbing Tracker startup')
```

## Future Enhancements (Technical)

### Phase 2 Additions
- RESTful API for mobile app
- Real-time updates with WebSockets
- Image uploads for routes (AWS S3 or Cloudinary)
- Background jobs with Celery
- Comprehensive test suite (pytest)
- CI/CD pipeline (GitHub Actions)

## Common Pitfall Avoidance

1. **Render PostgreSQL URL Format**: Render provides `postgres://` but SQLAlchemy 1.4+ requires `postgresql://`. Handle in config.
2. **Static Files**: Ensure static files are served correctly in production
3. **Database Connections**: Close sessions properly, use context managers
4. **Migrations**: Always review migration files before applying
5. **Environment Variables**: Never commit `.env` file to git
