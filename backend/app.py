from flask import Flask
from flask_cors import CORS
from routes.auth_routes import auth_bp

app = Flask(__name__)

# Allow all origins for Codespaces (development only)
CORS(app, resources={r"/*": {"origins": "*"}})

app.register_blueprint(auth_bp)

if __name__ == "__main__":
    import os
    app.run(host="0.0.0.0", port=5000, debug=True)