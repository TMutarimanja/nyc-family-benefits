from app import create_app

app = create_app()

# This ensures the app is available for gunicorn
application = app

if __name__ == "__main__":
    app.run(debug=True)