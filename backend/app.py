from flask import Flask
from flask_cors import CORS
from routes.auth_routes import auth_bp
from routes.transaction_routes import transaction_bp
from routes.user_routes import user_bp
from routes.face_routes import face_bp
from routes.verification_routes import verification_bp

app = Flask(__name__)

# Allow all origins for Codespaces (development only)
CORS(app, resources={r"/*": {"origins": "*"}})

app.register_blueprint(auth_bp)
app.register_blueprint(transaction_bp)
app.register_blueprint(user_bp)
app.register_blueprint(face_bp)
app.register_blueprint(verification_bp) 



if __name__ == "__main__":
    import os
    app.run(host="0.0.0.0", port=5000, debug=True)