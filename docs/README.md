# Climbing Tracker - Development Guide

## 📚 Documentation Overview

This project includes comprehensive documentation to guide development:

### 1. **PRD.md** (Product Requirements Document)
- **What**: Complete product specification
- **When to use**: Reference for ANY feature implementation
- **Key sections**: Data model, UI specs, business logic, user stories

### 2. **TECHNICAL_SPEC.md** (Technical Specification)
- **What**: Flask architecture, best practices, deployment config
- **When to use**: Reference for HOW to build each feature
- **Key sections**: Project structure, database schema, security, Render config

### 3. **IMPLEMENTATION_ROADMAP.md** (Build Guide)
- **What**: Step-by-step phases with example prompts
- **When to use**: Follow this order to build the app
- **Key sections**: 12 phases from setup to deployment

## 🚀 Quick Start

### Recommended Folder Structure

Put these docs in your repo like this:
```
climbing-tracker/
├── docs/
│   ├── PRD.md
│   ├── TECHNICAL_SPEC.md
│   └── IMPLEMENTATION_ROADMAP.md
├── README.md (this file)
└── (code will go here as you build)
```

### How to Use These Docs with Claude Code

**Step 1: Start with Phase 1**
```
I'm building the Climbing Tracker app. Please read these files:
- docs/PRD.md
- docs/TECHNICAL_SPEC.md
- docs/IMPLEMENTATION_ROADMAP.md

I'm starting with Phase 1: Project Setup & Infrastructure.

Please implement the tasks listed in Phase 1, following Flask best practices from the TECHNICAL_SPEC.
```

**Step 2: Build Phase by Phase**

For each subsequent phase:
```
I've completed Phase [X-1]. Now I'm on Phase [X]: [Phase Name].

Please implement the tasks for this phase according to the IMPLEMENTATION_ROADMAP.

Reference the PRD for exact requirements and TECHNICAL_SPEC for implementation details.
```

**Step 3: Test Each Phase**

After each phase, test using the success criteria:
```
I've implemented Phase [X]. Please help me verify the success criteria:
[paste success criteria from roadmap]

Show me how to test each one.
```

## 🎯 Key Principles

### 1. **Build Incrementally**
Don't try to build everything at once. Each phase builds on the previous one.

### 2. **Always Reference the Docs**
When asking Claude Code for help, attach or mention:
- PRD.md for WHAT to build
- TECHNICAL_SPEC.md for HOW to build it
- IMPLEMENTATION_ROADMAP.md for the ORDER to build

### 3. **Test Before Moving On**
Don't start Phase 5 if Phase 4 doesn't work. Fix issues before proceeding.

### 4. **Commit After Each Phase**
Use git to save your progress after completing each phase.

## 📱 Development Workflow

### Local Development
```bash
# Set up virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set environment variables
export FLASK_APP=wsgi.py
export FLASK_ENV=development
export DATABASE_URL=postgresql://localhost/climbing_tracker

# Initialize database
flask db upgrade

# Run app
flask run
```

### Deployment to Render

1. Push code to GitHub
2. Connect GitHub repo to Render
3. Render will auto-deploy using render.yaml
4. Set environment variables in Render dashboard
5. Database will auto-provision

## 🐛 Troubleshooting

### If something breaks:
1. Check the error message carefully
2. Reference the relevant section in PRD or TECHNICAL_SPEC
3. Ask Claude Code: "This feature isn't working. Here's the error: [error]. According to the PRD, it should [expected behavior]. Please help debug."

### Common Issues:

**Database connection fails**
- Check DATABASE_URL format (should be `postgresql://` not `postgres://`)
- Verify database is running
- Check migrations are applied

**Import errors**
- Verify `__init__.py` files exist in all directories
- Check app factory pattern is set up correctly
- Ensure all dependencies in requirements.txt

**Forms not submitting**
- Verify CSRF token in template
- Check form validation
- Look at browser console for JavaScript errors

## 🎨 Customization

Once the base app is working, you can customize:
- Colors and styling in `static/css/style.css`
- Add more route styles in the dropdown
- Adjust the rating scale
- Add new features to Stats page

## 📞 Getting Help

### Effective Prompts for Claude Code:

**Good Prompt** ✅:
```
Phase 4: The route list is showing but colors aren't working.

According to PRD.md section 3.3, routes should be:
- Green if sent with 0 takes
- Yellow if sent with 1+ takes  
- Red if attempted but not sent
- White if never attempted

Currently all routes are showing white.

Please help debug the color logic.
```

**Bad Prompt** ❌:
```
Colors not working, fix it
```

### When to reference each doc:

- **PRD**: "What should this feature do?"
- **TECHNICAL_SPEC**: "How should I structure this code?"
- **IMPLEMENTATION_ROADMAP**: "What should I build next?"

## ✅ Deployment Checklist

Before considering the app "done":

- [ ] All 12 phases completed
- [ ] Tested on mobile viewport
- [ ] Deployed to Render successfully
- [ ] Can create account and login
- [ ] Can log climbs via quick log
- [ ] Can create and edit routes
- [ ] Projects and wishlists working
- [ ] Recent climbs view working
- [ ] Color coding working correctly
- [ ] Auto-archive working (tested with 4 routes on same rope)
- [ ] Auto-remove projects/wishlists working

## 🎉 You're Ready!

Start with Phase 1 of the IMPLEMENTATION_ROADMAP and build incrementally.

Each phase should take 1-3 hours. Take breaks between phases.

Good luck! 🧗‍♂️
