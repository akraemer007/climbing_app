# Implementation Roadmap

## Purpose
This document provides a phased approach to building the Climbing Tracker application. Build in this order to ensure each phase works before moving to the next.

---

## Phase 1: Project Setup & Infrastructure ✓ DO THIS FIRST

**Goal**: Get the basic Flask app running locally and deployable to Render

### Tasks
1. **Initialize Project Structure**
   - Create directory structure (app/, templates/, static/, etc.)
   - Create `__init__.py` files
   - Set up `.gitignore` for Python projects

2. **Configuration**
   - Create `config.py` with Config class
   - Create `.env` file for local development (don't commit this!)
   - Create `requirements.txt` with all dependencies

3. **Flask App Factory**
   - Create `app/__init__.py` with `create_app()` function
   - Initialize Flask extensions (SQLAlchemy, Migrate, Login)
   - Create `wsgi.py` entry point

4. **Basic Template Structure**
   - Create `base.html` with navigation structure
   - Create placeholder pages for each tab
   - Add basic CSS for mobile layout

5. **Deployment Configuration**
   - Create `render.yaml` with web service and database
   - Set up GitHub repository
   - Connect to Render and verify deployment

**Success Criteria**:
- Flask app runs locally on `http://localhost:5000`
- "Hello World" or basic homepage displays
- App deploys successfully to Render (even if just showing a placeholder page)

**Testing**:
```bash
python wsgi.py  # Should start Flask server
# Visit localhost:5000 - should see something
```

---

## Phase 2: Database Models & Migrations ✓ DO THIS SECOND

**Goal**: Define all database models and create initial migration

### Tasks
1. **Create Models**
   - `User` model in `app/models.py`
   - `Route` model with all fields
   - `Attempt` model with all fields
   - `UserRoute` model with all fields
   - Include all relationships, indexes, and constraints

2. **Initialize Database**
   - Run `flask db init` to create migrations folder
   - Run `flask db migrate -m "Initial schema"` to create first migration
   - Review the migration file - verify it creates all tables correctly
   - Run `flask db upgrade` to apply migration

3. **Test Models in Flask Shell**
   - Create a test user
   - Create a test route
   - Create a test attempt
   - Verify relationships work

**Success Criteria**:
- All 4 tables created in database
- Can create records via Flask shell
- Relationships work (e.g., `route.attempts` returns attempts)
- Database deployed and migrated on Render

**Testing**:
```bash
flask shell
>>> from app.models import User, Route
>>> user = User(username='test', password_hash='test')
>>> db.session.add(user)
>>> db.session.commit()
>>> User.query.all()  # Should show the test user
```

---

## Phase 3: Authentication ✓ DO THIS THIRD

**Goal**: Get login/logout working so you can test as a logged-in user

### Tasks
1. **Create Authentication Forms**
   - Login form in `app/forms.py`
   - Registration form (for initial user creation)

2. **Create Auth Routes**
   - `auth.py` blueprint with login/logout routes
   - Registration route (can disable later if single user)

3. **Create Auth Templates**
   - `templates/auth/login.html`
   - `templates/auth/register.html`

4. **Flask-Login Setup**
   - User loader function
   - Login required decorator
   - Protect main routes

**Success Criteria**:
- Can create a user account
- Can log in with username/password
- Can log out
- Protected routes redirect to login when not authenticated

**Testing**:
- Visit `/register` - create an account
- Visit `/login` - log in
- Visit protected route - should work
- Log out - visiting protected route should redirect to login

---

## Phase 4: Route Creation & Display ✓ DO THIS FOURTH

**Goal**: Create routes and display them in a list

### Tasks
1. **Create Route Form**
   - Form with all fields: rope_number, rating, set_date, style, field_notes
   - Multi-select for style
   - Dropdown for rating with all YDS options

2. **Create Route Routes** (pun intended)
   - `GET /routes` - list all non-archived routes
   - `GET /routes/new` - form to create new route
   - `POST /routes` - handle route creation
   - `GET /routes/<id>` - route detail view

3. **Create Route Templates**
   - `templates/routes.html` - route list
   - `templates/route_form.html` - create/edit form
   - `templates/route_detail.html` - single route view

4. **Implement Route List Logic**
   - Display rope number, rating, set date
   - Filter to non-archived only
   - Sort by most recently attempted (will be empty for now)
   - Style rows (will be white since no attempts yet)

**Success Criteria**:
- Can create a route via form
- Route appears in list
- Can click route to see detail view
- Auto-archive logic works (test by creating 4 routes on same rope)

**Testing**:
- Create route on rope #1
- Create route on rope #2
- Create another route on rope #1
- Both should show in list
- Create 3rd and 4th route on rope #1 - oldest should auto-archive

---

## Phase 5: Attempt Logging (Basic) ✓ DO THIS FIFTH

**Goal**: Log attempts on existing routes

### Tasks
1. **Create Attempt Form**
   - Form with: route_id, sent (toggle), takes (dropdown), attempt_date, attempt_notes

2. **Add Attempt Logging to Route Detail**
   - "Log Attempt" button/FAB on route detail page
   - Form to submit attempt
   - Show attempt history table below route details

3. **Implement Attempt Routes**
   - `POST /attempts` - create new attempt
   - After submission, redirect back to route detail

4. **Update Route List Colors**
   - Implement color logic: green/yellow/red/white
   - Test with various attempt combinations

**Success Criteria**:
- Can log an attempt from route detail page
- Attempt appears in history table
- Route list colors update correctly
- Green for clean send, yellow for send with takes, red for failed attempt

**Testing**:
- Log failed attempt on route - should turn red
- Log send with 2 takes - should turn yellow
- Log clean send - should turn green
- Verify colors persist after refresh

---

## Phase 6: Quick Log Feature ✓ DO THIS SIXTH

**Goal**: Implement the main quick log workflow

### Tasks
1. **Create Quick Log Route**
   - `GET /log` - show quick log form
   - `POST /log/search` - AJAX endpoint to search routes by rope number
   - `POST /log/attempt` - log attempt from quick log

2. **Quick Log Template**
   - Rope number input
   - Display up to 3 recent routes for that rope
   - "Create New Route" button
   - Inline route creation form
   - Attempt logging form (appears after route selected/created)

3. **JavaScript Functionality**
   - Auto-search routes when rope number entered
   - Show/hide forms dynamically
   - Submit attempt and redirect to route detail

**Success Criteria**:
- Enter rope number, see existing routes
- Select route, attempt form appears
- Log attempt, redirected to route detail
- Create new route inline, then log attempt

**Testing**:
- Quick log on existing route
- Quick log on new rope (create route inline)
- Verify all form fields work
- Verify redirect to route detail after submission

---

## Phase 7: Projects & Wishlists ✓ DO THIS SEVENTH

**Goal**: Implement project and wishlist functionality

### Tasks
1. **Add User-Route Relationship Creation**
   - When route created, check if wishlist toggled
   - Create UserRoute entry with is_wishlist = true

2. **Project Toggle**
   - Add project toggle to route edit form
   - Add project toggle to route creation form
   - API endpoint: `POST /routes/<id>/toggle-project`

3. **Auto-Remove Logic**
   - On clean send: set is_project = false
   - On first attempt: set is_wishlist = false

4. **Project Filter**
   - Add toggle button to route list
   - Filter to only show user's projects
   - Bold project rows

5. **Update Route Creation Forms**
   - Add wishlist toggle (only when creating standalone, not in quick log)
   - Add project toggle (available in both creation flows)

**Success Criteria**:
- Can create route and mark as wishlist
- Wishlist removes on first attempt
- Can toggle project on/off
- Project removes automatically on clean send
- Project filter shows only projects
- Projects appear bold in lists

**Testing**:
- Create route, mark as wishlist
- Log attempt - wishlist should remove
- Mark route as project
- Log clean send - project should remove
- Toggle project filter - should show only projects

---

## Phase 8: Recent Climbs View ✓ DO THIS EIGHTH

**Goal**: Display last 20 attempts across all routes

### Tasks
1. **Create Recent Route**
   - `GET /recent` - show last 20 attempts

2. **Recent Template**
   - Display attempt info with route details
   - Apply color coding
   - Link to route detail

3. **Query Optimization**
   - Join with routes table
   - Order by attempt_date desc
   - Limit 20

**Success Criteria**:
- Shows last 20 attempts
- Newest first
- Colors and styling match route list
- Can click to view route detail

**Testing**:
- Log several attempts
- Visit recent page
- Should see all recent attempts with correct colors
- Click one - should go to route detail

---

## Phase 9: Route Editing ✓ DO THIS NINTH

**Goal**: Allow editing route details

### Tasks
1. **Add Edit Button to Route Detail**
   - "Edit" button at bottom of page
   - Click to enable inline editing

2. **Edit Mode**
   - All fields become editable
   - Can change rating, set_date, style, notes
   - Can toggle project status
   - "Save" and "Cancel" buttons

3. **Update Route Route**
   - `PUT /routes/<id>` or `POST /routes/<id>/edit` - handle updates

**Success Criteria**:
- Can edit all route fields
- Changes persist
- Can toggle project in edit mode
- Can cancel without saving

**Testing**:
- Edit route details
- Verify changes saved
- Edit route rating from "Not Set Yet" to actual rating
- Cancel edit - changes should not save

---

## Phase 10: Stats Page Placeholder ✓ DO THIS TENTH

**Goal**: Create stats page with placeholders

### Tasks
1. **Create Stats Route**
   - `GET /stats` - show stats page

2. **Stats Template**
   - "Analytics coming soon" message
   - Placeholder cards for future metrics
   - Use nice styling to make it look intentional

**Success Criteria**:
- Stats tab navigates to stats page
- Shows placeholder content
- Mobile responsive

---

## Phase 11: Mobile Polish & Final Touches ✓ DO THIS ELEVENTH

**Goal**: Optimize for mobile use at the gym

### Tasks
1. **Mobile Responsiveness**
   - Test all pages on mobile viewport
   - Adjust button sizes (min 44x44px)
   - Increase font sizes
   - Fix any overflow issues

2. **Form Enhancements**
   - Use `type="date"` for date pickers
   - Use `type="number"` for rope number
   - Use toggle switches for boolean fields
   - Ensure dropdowns work well on mobile

3. **Navigation**
   - Sticky bottom nav bar
   - Highlight active tab
   - Fast transitions

4. **Loading States**
   - Show loading indicators for AJAX requests
   - Disable buttons during submission

5. **Error Handling**
   - User-friendly error messages
   - Validation feedback on forms

**Success Criteria**:
- App works smoothly on mobile
- All touch targets large enough
- Forms easy to fill out
- No horizontal scrolling
- Fast and responsive

---

## Phase 12: Testing & Bug Fixes ✓ DO THIS LAST

**Goal**: Thorough testing and bug fixing

### Test Cases
1. **User Flows**
   - [ ] Complete quick log workflow
   - [ ] Create route standalone
   - [ ] Edit route details
   - [ ] Filter to projects
   - [ ] View recent climbs

2. **Edge Cases**
   - [ ] Create 4th route on same rope (test auto-archive)
   - [ ] Log clean send (test project removal)
   - [ ] Log first attempt (test wishlist removal)
   - [ ] Try invalid rope numbers
   - [ ] Leave required fields empty

3. **Data Integrity**
   - [ ] Verify routes/attempts persisting correctly
   - [ ] Check color coding with various attempt combos
   - [ ] Verify auto-remove logic working

4. **Mobile Testing**
   - [ ] Test on actual phone
   - [ ] Test all forms
   - [ ] Test navigation
   - [ ] Check layout at various screen sizes

---

## Deployment Checklist

Before going live:
- [ ] All environment variables set in Render
- [ ] Database migrations applied on Render
- [ ] SECRET_KEY generated and set
- [ ] Test login/logout on production
- [ ] Test creating route on production
- [ ] Test logging attempt on production
- [ ] Verify all static files loading
- [ ] Check logs for any errors

---

## Prompting Strategy for Claude Code

### For Each Phase:

**Phase Start Prompt Template**:
```
I'm building a climbing tracker app following this PRD (attached).

I'm on Phase X: [PHASE NAME]

Please implement [specific tasks from phase] following Flask best practices. 

Key requirements:
- Use the project structure from TECHNICAL_SPEC.md
- Follow the data model in PRD.md
- [Any phase-specific requirements]

Start by showing me the files you'll create/modify, then implement them.
```

**During Phase Prompt Template**:
```
[If something doesn't work or needs adjustment]

The [feature] isn't working correctly. Here's the issue: [describe issue]

According to the PRD, it should [expected behavior]. 

Please help me debug and fix this.
```

**Phase Completion Prompt**:
```
Phase X is complete. Please help me verify:
1. [Success criteria from phase]
2. [Testing steps from phase]

Show me how to test each part.
```

### Example Prompts:

**Phase 1 Example**:
```
I'm starting the Climbing Tracker project. I need to set up the basic Flask project structure following Flask best practices.

Please create:
1. Directory structure (app/, templates/, static/, etc.)
2. config.py with environment-based configuration
3. app/__init__.py with application factory pattern
4. wsgi.py entry point
5. requirements.txt with Flask, SQLAlchemy, Flask-Migrate, Flask-Login, etc.
6. render.yaml for deployment
7. Basic base.html template with navigation tabs

Use the PRD.md and TECHNICAL_SPEC.md as reference (attached).

After creating the files, show me how to run the app locally.
```

**Phase 4 Example**:
```
I'm on Phase 4: Route Creation & Display.

I've completed Phases 1-3 (setup, models, auth).

Now I need to implement:
1. WTForm for creating routes with all fields from PRD
2. Routes blueprint with /routes, /routes/new, /routes/<id>
3. Templates for route list and route detail
4. Auto-archive logic when 4th route added to same rope

The rating dropdown should have YDS ratings from 5.5 to 5.13a as specified in PRD.
Style should be multi-select.

Please implement these features.
```

---

## Tips for Success

### Do:
✅ Build one phase at a time
✅ Test each phase before moving to next
✅ Commit to git after each working phase
✅ Reference PRD and TECHNICAL_SPEC in every prompt
✅ Ask Claude to explain its approach before coding
✅ Run the app locally to test

### Don't:
❌ Skip phases or try to build everything at once
❌ Move forward with broken features
❌ Forget to test on mobile viewport
❌ Ignore errors or warnings
❌ Deploy without testing locally first

### If You Get Stuck:
1. Clearly describe what's not working
2. Show the error message or unexpected behavior
3. Reference the PRD section for expected behavior
4. Ask Claude to debug step-by-step

---

## Estimated Timeline

- Phase 1-2: 1-2 hours
- Phase 3: 1 hour
- Phase 4: 2 hours
- Phase 5: 2 hours
- Phase 6: 2-3 hours (most complex)
- Phase 7: 2 hours
- Phase 8: 1 hour
- Phase 9: 1 hour
- Phase 10: 30 minutes
- Phase 11: 2-3 hours
- Phase 12: 2-3 hours

**Total: ~15-20 hours of development**

Split across multiple sessions as needed. Claude Code can pick up where you left off if you reference the phase you're on.
