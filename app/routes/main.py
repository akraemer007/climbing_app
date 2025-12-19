from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db
from app.models import Route, Attempt
from app.forms import RouteForm
from datetime import date

bp = Blueprint('main', __name__)


@bp.route('/')
@bp.route('/index')
@login_required
def index():
    """Homepage / Quick Log"""
    return render_template('index.html')


@bp.route('/log')
@login_required
def log():
    """Quick log page"""
    return render_template('log.html')


@bp.route('/routes')
@login_required
def routes():
    """Routes list page - display all non-archived routes"""
    # Get all non-archived routes
    all_routes = Route.query.filter_by(archived=False).all()

    # Sort by most recently attempted (routes with no attempts will be at the end)
    # For now, just show all routes sorted by set_date (most recent first)
    all_routes = Route.query.filter_by(archived=False).order_by(Route.set_date.desc()).all()

    return render_template('routes.html', routes=all_routes)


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

    return render_template('route_detail.html', route=route, attempts=attempts)


@bp.route('/recent')
@login_required
def recent():
    """Recent attempts page"""
    return render_template('recent.html')


@bp.route('/stats')
@login_required
def stats():
    """Stats page"""
    return render_template('stats.html')
