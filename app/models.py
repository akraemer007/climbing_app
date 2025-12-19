from datetime import datetime, date
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from sqlalchemy import CheckConstraint, Index, TypeDecorator
from sqlalchemy.dialects.postgresql import ARRAY
import json
from app import db


class StringList(TypeDecorator):
    """Custom type for storing lists of strings - uses ARRAY in PostgreSQL, JSON in SQLite"""
    impl = db.String
    cache_ok = True

    def load_dialect_impl(self, dialect):
        if dialect.name == 'postgresql':
            return dialect.type_descriptor(ARRAY(db.String))
        else:
            return dialect.type_descriptor(db.String(255))

    def process_bind_param(self, value, dialect):
        if value is None:
            return value
        if dialect.name == 'postgresql':
            return value
        else:
            return json.dumps(value)

    def process_result_value(self, value, dialect):
        if value is None:
            return value
        if dialect.name == 'postgresql':
            return value
        else:
            return json.loads(value)


class User(UserMixin, db.Model):
    """User model for authentication"""
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    attempts = db.relationship('Attempt', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    user_routes = db.relationship('UserRoute', backref='user', lazy='dynamic', cascade='all, delete-orphan')

    def set_password(self, password):
        """Hash and set the user's password"""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        """Check if provided password matches hash"""
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f'<User {self.username}>'


class Route(db.Model):
    """Route model for climbing routes"""
    __tablename__ = 'routes'

    id = db.Column(db.Integer, primary_key=True)
    rope_number = db.Column(db.Integer, nullable=False)
    route_color = db.Column(db.String(20), nullable=False)
    rating = db.Column(db.String(20), nullable=False, default='Not Set Yet')
    set_date = db.Column(db.Date, nullable=False, default=date.today)
    # Use ARRAY for PostgreSQL, JSON for SQLite
    style = db.Column(StringList, nullable=True)
    field_notes = db.Column(db.Text, nullable=True)
    archived = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    attempts = db.relationship('Attempt', backref='route', lazy='dynamic', cascade='all, delete-orphan')
    user_routes = db.relationship('UserRoute', backref='route', lazy='dynamic', cascade='all, delete-orphan')

    # Constraints
    __table_args__ = (
        CheckConstraint('rope_number >= 1 AND rope_number <= 200', name='check_rope_number_range'),
        Index('idx_routes_rope_archived', 'rope_number', 'archived'),
        Index('idx_routes_set_date', 'set_date'),
    )

    def __repr__(self):
        return f'<Route {self.rope_number} - {self.rating}>'


class Attempt(db.Model):
    """Attempt model for logging climb attempts"""
    __tablename__ = 'attempts'

    id = db.Column(db.Integer, primary_key=True)
    route_id = db.Column(db.Integer, db.ForeignKey('routes.id', ondelete='CASCADE'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    sent = db.Column(db.Boolean, nullable=False)
    takes = db.Column(db.Integer, nullable=False)
    attempt_date = db.Column(db.Date, nullable=False, default=date.today)
    attempt_notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    # Constraints
    __table_args__ = (
        CheckConstraint('takes >= 0', name='check_takes_non_negative'),
        Index('idx_attempts_route_user', 'route_id', 'user_id'),
        Index('idx_attempts_date', 'attempt_date'),
    )

    def __repr__(self):
        status = 'sent' if self.sent else 'failed'
        return f'<Attempt route_id={self.route_id} {status} takes={self.takes}>'


class UserRoute(db.Model):
    """UserRoute model for projects and wishlists"""
    __tablename__ = 'user_routes'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    route_id = db.Column(db.Integer, db.ForeignKey('routes.id', ondelete='CASCADE'), nullable=False)
    is_project = db.Column(db.Boolean, default=False, nullable=False)
    is_wishlist = db.Column(db.Boolean, default=False, nullable=False)
    project_create_date = db.Column(db.Date, nullable=True)
    wishlist_create_date = db.Column(db.Date, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Constraints
    __table_args__ = (
        db.UniqueConstraint('user_id', 'route_id', name='unique_user_route'),
        CheckConstraint('NOT (is_project AND is_wishlist)', name='check_project_wishlist_exclusive'),
        Index('idx_user_routes_user_project', 'user_id', 'is_project'),
        Index('idx_user_routes_user_wishlist', 'user_id', 'is_wishlist'),
    )

    def __repr__(self):
        flags = []
        if self.is_project:
            flags.append('project')
        if self.is_wishlist:
            flags.append('wishlist')
        flag_str = ', '.join(flags) if flags else 'none'
        return f'<UserRoute user_id={self.user_id} route_id={self.route_id} [{flag_str}]>'
