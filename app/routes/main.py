from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from app import db
from app.models import Route, Attempt, UserRoute
from app.forms import RouteForm, RouteEditForm, AttemptForm
from datetime import date, timedelta

bp = Blueprint('main', __name__)


def get_route_status(route, user_id):
    """
    Calculate route status color based on user's attempts.
    Per PRD Section 4.5 Route Status Calculation:
    1. GREEN: User has sent with 0 takes at least once (highest priority)
    2. YELLOW: User has sent with 1+ takes but never clean
    3. RED: User has attempted but never sent
    4. WHITE: User has never attempted
    """
    attempts = Attempt.query.filter_by(route_id=route.id, user_id=user_id).all()

    if not attempts:
        return 'white'

    # Check for clean send (sent with 0 takes)
    if any(a.sent and a.takes == 0 for a in attempts):
        return 'green'

    # Check for any send (with takes)
    if any(a.sent for a in attempts):
        return 'yellow'

    # Has attempts but never sent
    return 'red'


@bp.route('/')
@bp.route('/index')
@login_required
def index():
    """Homepage - redirect to routes list"""
    return redirect(url_for('main.routes'))


@bp.route('/log')
@login_required
def log():
    """Quick log page"""
    # Create forms for the quick log page
    route_form = RouteForm()
    attempt_form = AttemptForm()
    return render_template('log.html', route_form=route_form, attempt_form=attempt_form)


@bp.route('/log/search', methods=['POST'])
@login_required
def log_search():
    """AJAX endpoint to search routes by rope number"""
    rope_number = request.json.get('rope_number')

    if not rope_number:
        return {'routes': []}, 200

    try:
        rope_num = int(rope_number)
        if rope_num < 1 or rope_num > 200:
            return {'routes': []}, 200
    except ValueError:
        return {'routes': []}, 200

    # Get up to 3 most recent non-archived routes for this rope number
    routes = Route.query.filter_by(
        rope_number=rope_num,
        archived=False
    ).order_by(Route.set_date.desc()).limit(3).all()

    # Convert routes to JSON
    routes_data = []
    for route in routes:
        routes_data.append({
            'id': route.id,
            'rope_number': route.rope_number,
            'route_color': route.route_color,
            'rating': route.rating,
            'set_date': route.set_date.strftime('%b %d, %Y'),
            'style': route.style if route.style else []
        })

    return {'routes': routes_data}, 200


@bp.route('/routes')
@login_required
def routes():
    """Routes list page - display all non-archived routes within last 90 days"""
    # Check filter type: 'all', 'projects', or 'wishlists'
    filter_type = request.args.get('filter', 'all')

    # Get all non-archived routes created in the last 90 days
    ninety_days_ago = date.today() - timedelta(days=90)
    all_routes = Route.query.filter(
        Route.archived == False,
        Route.set_date >= ninety_days_ago
    ).all()

    # Calculate status color, last attempt date, and project/wishlist status for each route
    routes_with_status = []
    for route in all_routes:
        # Get the most recent attempt for this route by current user
        last_attempt = Attempt.query.filter_by(
            route_id=route.id,
            user_id=current_user.id
        ).order_by(Attempt.attempt_date.desc()).first()

        # Get UserRoute entry to check if it's a project or wishlist
        user_route = UserRoute.query.filter_by(
            user_id=current_user.id,
            route_id=route.id
        ).first()

        is_project = user_route.is_project if user_route else False
        is_wishlist = user_route.is_wishlist if user_route else False

        # Apply filter
        if filter_type == 'projects' and not is_project:
            continue
        elif filter_type == 'wishlists' and not is_wishlist:
            continue

        route_data = {
            'route': route,
            'status': get_route_status(route, current_user.id),
            'last_attempted': last_attempt.attempt_date if last_attempt else None,
            'is_project': is_project,
            'is_wishlist': is_wishlist
        }
        routes_with_status.append(route_data)

    # Sort by:
    # 1. Routes with attempts first (by last attempted, most recent first)
    # 2. Routes without attempts second (by set_date, most recent first)
    routes_with_status.sort(
        key=lambda x: (
            x['last_attempted'] is None,  # False (has attempts) comes before True (no attempts)
            -(x['last_attempted'].toordinal() if x['last_attempted'] else x['route'].set_date.toordinal())
        )
    )

    return render_template('routes.html', routes=routes_with_status, filter_type=filter_type)


@bp.route('/routes/new', methods=['GET', 'POST'])
@login_required
def route_new():
    """Create new route"""
    form = RouteForm()

    if form.validate_on_submit():
        # Create new route
        route = Route(
            rope_number=form.rope_number.data,
            route_color=form.route_color.data,
            rating=form.rating.data,
            set_date=form.set_date.data,
            style=form.style.data if form.style.data else None,
            field_notes=form.field_notes.data
        )
        db.session.add(route)
        db.session.flush()  # Get route.id before creating UserRoute

        # Create UserRoute entry if wishlist or project is checked
        if form.is_wishlist.data or form.is_project.data:
            user_route = UserRoute(
                user_id=current_user.id,
                route_id=route.id,
                is_wishlist=form.is_wishlist.data,
                is_project=form.is_project.data,
                wishlist_create_date=date.today() if form.is_wishlist.data else None,
                project_create_date=date.today() if form.is_project.data else None
            )
            db.session.add(user_route)

        # Auto-archive logic: if this is the 4th route on this rope, archive the oldest
        routes_on_rope = Route.query.filter_by(
            rope_number=route.rope_number,
            archived=False
        ).order_by(Route.set_date.asc()).all()

        if len(routes_on_rope) >= 4:
            # Archive the oldest route (first in the list when sorted by set_date ascending)
            oldest_route = routes_on_rope[0]
            oldest_route.archived = True
            flash(f'Route on rope #{oldest_route.rope_number} (set {oldest_route.set_date}) was auto-archived.', 'info')

        db.session.commit()
        flash(f'Route #{route.rope_number} created successfully!', 'success')
        return redirect(url_for('main.route_detail', id=route.id))

    return render_template('route_form.html', form=form, title='Create New Route')


@bp.route('/routes/<int:id>')
@login_required
def route_detail(id):
    """Route detail view"""
    route = Route.query.get_or_404(id)

    # Get all attempts for this route by the current user, sorted by date (most recent first)
    attempts = Attempt.query.filter_by(
        route_id=route.id,
        user_id=current_user.id
    ).order_by(Attempt.attempt_date.desc()).all()

    # Get UserRoute entry to check if it's a project
    user_route = UserRoute.query.filter_by(
        user_id=current_user.id,
        route_id=route.id
    ).first()

    is_project = user_route.is_project if user_route else False

    # Create attempt form pre-populated with route_id
    attempt_form = AttemptForm()
    attempt_form.route_id.data = route.id

    # Create edit form pre-populated with route data
    edit_form = RouteEditForm(obj=route)
    edit_form.is_project.data = is_project

    return render_template('route_detail.html', route=route, attempts=attempts, attempt_form=attempt_form, edit_form=edit_form, is_project=is_project)


@bp.route('/routes/<int:id>/edit', methods=['POST'])
@login_required
def route_edit(id):
    """Edit route details"""
    route = Route.query.get_or_404(id)
    form = RouteEditForm()

    if form.validate_on_submit():
        # Update route fields
        route.rope_number = form.rope_number.data
        route.route_color = form.route_color.data
        route.rating = form.rating.data
        route.set_date = form.set_date.data
        route.style = form.style.data if form.style.data else None
        route.field_notes = form.field_notes.data

        # Handle project toggle
        user_route = UserRoute.query.filter_by(
            user_id=current_user.id,
            route_id=route.id
        ).first()

        if form.is_project.data:
            if user_route:
                user_route.is_project = True
                user_route.project_create_date = date.today() if not user_route.project_create_date else user_route.project_create_date
                user_route.is_wishlist = False
            else:
                user_route = UserRoute(
                    user_id=current_user.id,
                    route_id=route.id,
                    is_project=True,
                    project_create_date=date.today()
                )
                db.session.add(user_route)
        else:
            if user_route:
                user_route.is_project = False
                user_route.project_create_date = None

        db.session.commit()
        flash('Route updated successfully!', 'success')
        return redirect(url_for('main.route_detail', id=route.id))

    flash('Error updating route. Please try again.', 'error')
    return redirect(url_for('main.route_detail', id=route.id))


@bp.route('/routes/<int:id>/toggle-project', methods=['POST'])
@login_required
def toggle_project(id):
    """Toggle project status for a route"""
    route = Route.query.get_or_404(id)

    # Get or create UserRoute entry
    user_route = UserRoute.query.filter_by(
        user_id=current_user.id,
        route_id=route.id
    ).first()

    if user_route:
        # Toggle project status
        user_route.is_project = not user_route.is_project
        if user_route.is_project:
            user_route.project_create_date = date.today()
            # Ensure wishlist is false (mutually exclusive)
            user_route.is_wishlist = False
            user_route.wishlist_create_date = None
        else:
            user_route.project_create_date = None
    else:
        # Create new UserRoute entry with project = true
        user_route = UserRoute(
            user_id=current_user.id,
            route_id=route.id,
            is_project=True,
            is_wishlist=False,
            project_create_date=date.today()
        )
        db.session.add(user_route)

    db.session.commit()

    status = 'added to' if user_route.is_project else 'removed from'
    flash(f'Route {status} projects.', 'success')

    return redirect(url_for('main.route_detail', id=route.id))


@bp.route('/attempts', methods=['POST'])
@login_required
def log_attempt():
    """Log a new attempt for a route"""
    form = AttemptForm()

    if form.validate_on_submit():
        # Parse takes value (convert "10+" to 10)
        takes_value = form.takes.data
        if takes_value == '10+':
            takes_int = 10
        else:
            takes_int = int(takes_value)

        # Check if this is the first attempt for this route by this user
        first_attempt = Attempt.query.filter_by(
            route_id=form.route_id.data,
            user_id=current_user.id
        ).first() is None

        # Create new attempt record
        attempt = Attempt(
            route_id=form.route_id.data,
            user_id=current_user.id,
            sent=form.sent.data,
            takes=takes_int,
            attempt_date=form.attempt_date.data,
            attempt_notes=form.attempt_notes.data if form.attempt_notes.data else None
        )
        db.session.add(attempt)

        # Auto-remove logic per PRD Section 2.4
        user_route = UserRoute.query.filter_by(
            user_id=current_user.id,
            route_id=form.route_id.data
        ).first()

        if user_route:
            # On first attempt: set is_wishlist = false
            if first_attempt and user_route.is_wishlist:
                user_route.is_wishlist = False
                user_route.wishlist_create_date = None
                flash('Route removed from wishlist (first attempt logged).', 'info')

            # On clean send (sent with 0 takes): set is_project = false
            if attempt.sent and takes_int == 0 and user_route.is_project:
                user_route.is_project = False
                user_route.project_create_date = None
                flash('Route removed from projects (clean send!).', 'info')

        db.session.commit()

        # Flash success message
        status = 'Sent' if attempt.sent else 'Attempted'
        flash(f'{status} logged successfully!', 'success')

        return redirect(url_for('main.route_detail', id=form.route_id.data))

    # If form validation fails, redirect back with error
    flash('Error logging attempt. Please try again.', 'error')
    route_id = request.form.get('route_id', 1)
    return redirect(url_for('main.route_detail', id=route_id))


@bp.route('/recent')
@login_required
def recent():
    """Recent attempts page - display last 30 attempts"""
    # Get last 30 attempts for current user with route details
    recent_attempts = db.session.query(Attempt, Route).join(
        Route, Attempt.route_id == Route.id
    ).filter(
        Attempt.user_id == current_user.id
    ).order_by(
        Attempt.attempt_date.desc()
    ).limit(30).all()

    # Build attempt data with route info, color status, and project status
    attempts_data = []
    for attempt, route in recent_attempts:
        # Get attempt color status
        if attempt.sent and attempt.takes == 0:
            status = 'green'  # Clean send
        elif attempt.sent:
            status = 'yellow'  # Send with takes
        else:
            status = 'red'  # Failed attempt

        # Check if route is a project
        user_route = UserRoute.query.filter_by(
            user_id=current_user.id,
            route_id=route.id
        ).first()
        is_project = user_route.is_project if user_route else False

        attempts_data.append({
            'attempt': attempt,
            'route': route,
            'status': status,
            'is_project': is_project
        })

    return render_template('recent.html', attempts=attempts_data)


@bp.route('/stats')
@login_required
def stats():
    """Stats page"""
    return render_template('stats.html')
