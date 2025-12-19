# Product Requirements Document: Climbing Route Tracker

## 1. Overview

### 1.1 Purpose
A personal climbing route tracking application for logging climbs at a climbing gym with ~200 numbered ropes. The app enables quick logging of attempts, tracking projects and wishlists, and viewing climb history.

### 1.2 Target User
Individual climbers who want to track their personal progress. Will be used exclusively on mobile devices at the gym. Built to support multiple users in the future.

### 1.3 Technology Stack
- **Backend**: Python with Flask framework
- **Database**: PostgreSQL
- **Deployment**: Render.com (deployed from GitHub)
- **Target Platform**: Mobile web (responsive design)

---

## 2. Data Model

### 2.1 Users Table
```
users
- id (PK, integer, auto-increment)
- username (string, unique, required)
- password_hash (string, required)
- created_at (timestamp, default: now)
```

**Notes**: 
- Simple username/password authentication
- Built to support multiple users, but initially single user

### 2.2 Routes Table
```
routes
- id (PK, integer, auto-increment)
- rope_number (integer, required, range: 1-200)
- route_color (string, required, dropdown options below)
- rating (string, required, see Rating Options below)
- set_date (date, required, default: today)
- style (array/JSON, multi-select from Style Options below)
- field_notes (text, optional)
- archived (boolean, default: false)
- created_at (timestamp, default: now)
- updated_at (timestamp, default: now)
```

**Route Color Options** (dropdown):
- Red (default)
- Green
- Yellow
- White
- Purple
- Blue
- Pink
- Black
- Other

**Rating Options** (in exact order for dropdown):
1. Not Set Yet (default)
2. 5.5
3. 5.6
4. 5.7
5. 5.8
6. 5.9
7. 5.10a
8. 5.10b
9. 5.10c
10. 5.10d
11. 5.11a
12. 5.11b
13. 5.11c
14. 5.11d
15. 5.12a
16. 5.12b
17. 5.12c
18. 5.12d
19. 5.13a
20. Other

**Style Options** (multi-select):
- Overhang
- Slab
- Vertical
- Crimpy
- Juggy
- Technical
- Powerful
- Endurance
- Mixed
- Unknown

**Business Rules**:
- Routes are distinguished by rope_number, set_date, and rating
- Multiple routes can exist on the same rope_number (routes get reset over time)
- When a 4th route is created for a rope_number, automatically archive the oldest route (by set_date) for that rope_number
- Rope numbers are integers only (1-200)
- Set date can be edited after creation

### 2.3 Attempts Table
```
attempts
- id (PK, integer, auto-increment)
- route_id (FK -> routes.id, required)
- user_id (FK -> users.id, required)
- sent (boolean, required)
- takes (integer, required, range: 0-10+)
- attempt_date (date, required, default: today)
- attempt_notes (text, optional)
- created_at (timestamp, default: now)
```

**Business Rules**:
- Takes = rests + falls
- Takes = 0 means clean send
- Attempt date defaults to today but can be changed to past dates
- Attempt notes are optional

### 2.4 User Routes Table (Join Table for Projects & Wishlists)
```
user_routes
- id (PK, integer, auto-increment)
- user_id (FK -> users.id, required)
- route_id (FK -> routes.id, required)
- is_project (boolean, default: false)
- is_wishlist (boolean, default: false)
- project_create_date (date, nullable)
- wishlist_create_date (date, nullable)
- created_at (timestamp, default: now)
- updated_at (timestamp, default: now)

UNIQUE constraint on (user_id, route_id)
```

**Business Rules**:
- is_project and is_wishlist are mutually exclusive (cannot both be true)
- When a route is first attempted (first entry in attempts table), automatically set is_wishlist = false
- When a route is sent with 0 takes, automatically set is_project = false
- Projects can be manually toggled on/off via route edit
- Wishlists are set during route creation (only when creating a route without immediately logging an attempt)
- project_create_date is set when is_project becomes true
- wishlist_create_date is set when is_wishlist becomes true

---

## 3. User Interface Specifications

### 3.1 Navigation Structure (Bottom Tabs)
Four main tabs:
1. **Log** - Quick log form
2. **Routes** - List of all routes with filters
3. **Recent** - Recent climbs view (last 20 attempts)
4. **Stats** - Analytics placeholders only (future implementation)

### 3.2 Log Tab (Quick Log)

**Layout**:
1. Rope number text input field
2. Up to 3 most recent routes for that rope number (sorted by set_date, newest first)
3. "Create New Route" button
4. Attempt logging form (appears after route selection/creation)

**Flow**:
1. User enters rope number (text input)
2. System displays up to 3 most recent routes for that rope
   - If 0 routes exist: show only "Create New Route" button
   - If 1-3 routes exist: show selectable list + "Create New Route" button
3. User selects existing route OR clicks "Create New Route"
4. If "Create New Route":
   - Inline form appears with:
     - Rating dropdown (default: "Not Set Yet")
     - Set Date picker (default: today, can be changed to past)
     - Style multi-select dropdown
     - Field Notes textarea (optional)
     - **No wishlist toggle** (wishlist only available when creating route outside of logging flow)
     - **Project toggle** (optional, can mark as project during creation)
   - "Save Route" and "Cancel" buttons
5. Once route selected/created, attempt logging form appears below:
   - Sent: Toggle switch (Yes/No)
   - Takes: Dropdown (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10+)
   - Date: Date picker (default: today)
   - Attempt Notes: Textarea (optional)
6. User taps "Log Attempt" button
7. System creates attempt record and navigates to Route Detail view for that route

**Validation**:
- Rope number must be integer 1-200
- All required fields must be filled before submission

### 3.3 Routes Tab (Route List)

**Display Format** (one line per route):
- Top left: "Rope {number}" (e.g., "Rope 42")
- Top right: "{color} - {rating}" (e.g., "Red - 5.10a")
- Set date below
- Last attempt date (from attempts table)
- Bold entire row if route is a project for current user

**Color Coding** (hierarchy):
1. **Green**: User has sent with 0 takes at least once (highest priority)
2. **Yellow**: User has sent with 1+ takes but never clean
3. **Red**: User has attempted but never sent
4. **White/Default**: User has never attempted (wishlist or created but not attempted)

**Sorting**:
- Default sort: Two-tier sorting
  1. Routes with attempts: Sorted by last attempt date (most recent first)
  2. Routes without attempts: Sorted by set_date (most recent first)
- This ensures newly added wishlisted routes appear at the top of the un-attempted section

**Filters**:
- Three filter buttons: "All", "Projects", "Wishlists"
- "All" shows all non-archived routes (default)
- "Projects" shows only routes where current user has is_project = true
- "Wishlists" shows only routes where current user has is_wishlist = true
- When filtered, same display format, color coding, and sorting applies
- Active filter button is highlighted

**Actions**:
- Tap any route to navigate to Route Detail view
- Display only non-archived routes by default

### 3.4 Route Detail View

**Layout**:
1. Route details section (top):
   - Route color and rating at top (format: "Red - 5.10a")
   - Set date
   - Rope number
   - Style(s)
   - Field notes
   
2. Attempts history table (below route details):
   - Columns: Date | Sent | Takes | Notes
   - Sorted: Most recent attempt at top
   - Apply same color coding as route list (green/yellow/red) to each row
   
3. Floating Action Button: "Log" (bottom right)
   - Taps to show attempt logging form (same as Quick Log attempt form)
   
4. "Edit" button (bottom of page)
   - Enables inline editing of all route fields
   - All fields editable including set_date
   - Can toggle project status here
   - Cannot toggle wishlist (wishlist removed after first attempt)
   - "Save" and "Cancel" buttons appear when in edit mode

**Navigation**:
- Back button returns to Routes List view
- After logging new attempt from this view, stay on Route Detail view (refresh data)

### 3.5 Recent Tab (Recent Climbs)

**Display**:
- Shows last 30 attempts across all routes
- For each attempt, display:
  - Rope number (without "#" prefix)
  - Route color and rating (format: "Red - 5.10a")
  - Set date
  - Attempt date
  - Apply same color coding (green/yellow/red/white)
  - Bold if route is a project
- Sorted: Most recent attempt first

**Actions**:
- Tap any climb to navigate to that Route Detail view

### 3.6 Stats Tab

**Content**:
- Placeholder text: "Analytics coming soon"
- Placeholder components for future metrics:
  - Total routes climbed
  - Success rate
  - Hardest grade sent
  - Climbs per week/month
  - Progress over time graphs

---

## 4. Business Logic & Rules

### 4.1 Auto-Archive Logic
- When creating a 4th route on the same rope_number:
  - Find oldest route (by set_date) for that rope_number
  - Set archived = true
  - Archived routes still appear in stats/history but not in main route lists
  - Archived routes can be unarchived via route edit

### 4.2 Project Auto-Removal
- When an attempt is logged with sent = true AND takes = 0:
  - System automatically sets is_project = false for that user-route relationship
  - User can manually re-add as project if desired

### 4.3 Wishlist Auto-Removal
- When first attempt is logged for a route:
  - System automatically sets is_wishlist = false for that user-route relationship
  - Cannot be re-added to wishlist

### 4.4 Wishlist Creation
- Wishlist toggle only available when creating a route standalone (not during attempt logging flow)
- To create a wishlisted route:
  - User must navigate to route creation form (outside of Quick Log)
  - Fill in route details
  - Toggle "Add to Wishlist"
  - System creates route and user_routes entry with is_wishlist = true

### 4.5 Route Status Calculation
For determining row color on route lists:
1. Query all attempts for route by current user
2. If any attempt has sent = true AND takes = 0: GREEN
3. Else if any attempt has sent = true: YELLOW
4. Else if any attempts exist: RED
5. Else: WHITE (no attempts logged)

---

## 5. Technical Requirements

### 5.1 Authentication
- Username/password authentication
- Flask sessions for maintaining logged-in state
- Password hashing using werkzeug.security
- Single user initially, but built to support multiple users

### 5.2 Environment Variables (Render)
```
DATABASE_URL=<provided by Render>
SECRET_KEY=<randomly generated Flask secret key>
FLASK_ENV=production
```

### 5.3 Database Migrations
- Use Flask-Migrate (Alembic) for database schema versioning
- Include migration files in repository

### 5.4 Mobile Responsiveness
- Primary target: Mobile phone screens
- Touch-friendly buttons (minimum 44x44px tap targets)
- Large, easy-to-read fonts
- Minimal typing required (use dropdowns/toggles where possible)
- Floating Action Button for primary actions

### 5.5 Render Deployment
- Deploy from GitHub repository
- PostgreSQL database provided by Render
- Set environment variables in Render dashboard
- Use default Render URL (*.onrender.com)

---

## 6. Future Enhancements (Out of Scope for V1)

### 6.1 Not Included in Initial Build
- Analytics/statistics functionality (tab exists with placeholders)
- Editing individual attempts (only route editing supported)
- Custom domain
- Social features/sharing
- Photo uploads for routes
- Route voting/rating system
- Exporting data
- Advanced filtering beyond projects toggle

### 6.2 Potential Future Features
- Project-specific attributes beyond just the flag
- Route search functionality
- More granular archiving controls
- Bulk operations
- User profiles and settings

---

## 7. User Stories

### 7.1 Quick Logging (Primary Use Case)
"As a climber at the gym, I want to quickly log my climbs so I can track my progress without disrupting my climbing session"

**Acceptance Criteria**:
- Can log a climb in under 30 seconds
- Can select from recent routes on same rope
- Can create new route inline if needed
- Minimal typing required

### 7.2 Tracking Projects
"As a climber, I want to mark certain routes as projects so I can focus my training on routes that challenge me"

**Acceptance Criteria**:
- Can toggle project status on any route
- Can filter route list to see only projects
- Projects automatically removed after clean send
- Projects visually distinguished (bold) in lists

### 7.3 Managing Wishlists
"As a climber, I want to mark routes I haven't tried yet as wishlist items so I remember to attempt them"

**Acceptance Criteria**:
- Can add routes to wishlist during creation
- Wishlist items automatically removed after first attempt
- Wishlist items visually identifiable (white/not attempted)

### 7.4 Viewing History
"As a climber, I want to see my attempt history for each route so I can track my improvement over time"

**Acceptance Criteria**:
- Route detail view shows all attempts in chronological order
- Can see dates, results, takes, and notes for each attempt
- Can see overall route status (sent/not sent, clean send)

### 7.5 Recent Activity
"As a climber, I want to see my recent climbs so I can review what I've been working on"

**Acceptance Criteria**:
- Recent tab shows last 20 attempts
- Can tap any recent climb to see full route details
- Recent climbs show key info: rope, rating, dates, status

---

## 8. Edge Cases & Error Handling

### 8.1 Data Validation
- Invalid rope number (not 1-200): Show error, don't submit
- Missing required fields: Highlight missing fields, don't submit
- Future date for attempt: Allow (user might be pre-logging)
- Future date for set_date: Allow (routes might be set in advance)

### 8.2 Concurrent Users (Future)
- Last write wins for route edits
- Attempt logs are independent per user
- Projects/wishlists are per-user, no conflicts

### 8.3 No Routes for Rope Number
- Show "No routes found for rope #X" message
- Display "Create New Route" button prominently

### 8.4 Archived Routes
- Don't show in main route list
- Still show in attempt history and stats
- Can be unarchived via route edit (if user navigates to it)

### 8.5 Rating "Not Set Yet"
- Valid rating value
- Can be updated later via route edit
- Shows in lists as "Not Set Yet" text

---

## 9. Success Metrics (Future Monitoring)

### 9.1 Usage Metrics
- Number of attempts logged per session
- Time to log an attempt (target: <30 seconds)
- Routes created vs attempts logged ratio
- Project completion rate (clean sends on projects)

### 9.2 User Engagement
- Daily/weekly active users
- Average session duration
- Feature usage (quick log vs route detail logging)

---

## 10. Development Notes

### 10.1 Database Indexes
Recommended indexes for performance:
- routes(rope_number, archived)
- routes(set_date)
- attempts(route_id, user_id)
- attempts(attempt_date)
- user_routes(user_id, route_id)
- user_routes(user_id, is_project)
- user_routes(user_id, is_wishlist)

### 10.2 Testing Considerations
- Test auto-archive with 4+ routes on same rope
- Test project auto-removal on clean send
- Test wishlist auto-removal on first attempt
- Test color hierarchy logic with various attempt combinations
- Test multi-select style dropdown
- Test date pickers with past/future dates

### 10.3 Code Organization
```
/
├── app.py (Flask app initialization)
├── models.py (SQLAlchemy models)
├── routes.py (Flask routes/views)
├── forms.py (WTForms for validation)
├── templates/
│   ├── base.html
│   ├── log.html
│   ├── routes.html
│   ├── route_detail.html
│   ├── recent.html
│   └── stats.html
├── static/
│   ├── css/
│   └── js/
├── migrations/ (Flask-Migrate)
├── requirements.txt
└── README.md
```

### 10.4 Security Considerations
- Password hashing (werkzeug.security.generate_password_hash)
- CSRF protection (Flask-WTF)
- SQL injection prevention (SQLAlchemy ORM)
- Session security (SECRET_KEY environment variable)
- Input validation on all forms

---

## 11. Glossary

- **Route**: A climbing path on a specific rope, set on a specific date with a specific rating
- **Attempt**: A single try at climbing a route by a user
- **Clean Send**: Successfully completing a route with 0 takes (no falls or rests)
- **Takes**: Number of falls + rests on a climbing attempt
- **Project**: A route that a user has identified as something they want to focus training on
- **Wishlist**: A route that a user has marked as wanting to attempt (before first attempt)
- **Set Date**: The date a route was created/set by the gym
- **Attempt Date**: The date a user attempted a route
- **Archived**: Routes that are no longer active but preserved in history
- **YDS**: Yosemite Decimal System, the rating system for route difficulty

---

## Document Version
- **Version**: 1.0
- **Date**: December 19, 2024
- **Author**: Product Specification
- **Status**: Ready for Development
