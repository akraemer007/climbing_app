from flask import Blueprint, render_template

bp = Blueprint('auth', __name__, url_prefix='/auth')


@bp.route('/login')
def login():
    """Login page - will be implemented in Phase 3"""
    return render_template('auth/login.html')


@bp.route('/logout')
def logout():
    """Logout - will be implemented in Phase 3"""
    return 'Logout (to be implemented in Phase 3)'
