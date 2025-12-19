from app import create_app, db

app = create_app()


@app.shell_context_processor
def make_shell_context():
    """Make database and models available in Flask shell"""
    from app.models import User, Route, Attempt, UserRoute
    return {
        'db': db,
        'User': User,
        'Route': Route,
        'Attempt': Attempt,
        'UserRoute': UserRoute
    }


if __name__ == '__main__':
    app.run(debug=True)
