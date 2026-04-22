from flask_bcrypt import Bcrypt
from flask_jwt_extended import create_access_token
from database.db import db, User

bcrypt = Bcrypt()

def register_user(email, password):
    if User.query.filter_by(email=email).first():
        return {"error": "User already exists"}, 400
        
    hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
    new_user = User(email=email, password_hash=hashed_password)
    db.session.add(new_user)
    db.session.commit()
    
    return {"message": "User created successfully"}, 201

def authenticate_user(email, password):
    user = User.query.filter_by(email=email).first()
    if user and bcrypt.check_password_hash(user.password_hash, password):
        access_token = create_access_token(identity=user.id)
        return {"access_token": access_token}, 200
    return {"error": "Invalid credentials"}, 401
