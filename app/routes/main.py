from flask import Blueprint, render_template

bp = Blueprint('main', __name__)


@bp.route('/')
@bp.route('/index')
def index():
    """Homepage / Quick Log"""
    return render_template('index.html')


@bp.route('/log')
def log():
    """Quick log page"""
    return render_template('log.html')


@bp.route('/routes')
def routes():
    """Routes list page"""
    return render_template('routes.html')


@bp.route('/recent')
def recent():
    """Recent attempts page"""
    return render_template('recent.html')


@bp.route('/stats')
def stats():
    """Stats page"""
    return render_template('stats.html')
