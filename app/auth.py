from jose import jwt

SECRET = "secret"

def create_token(user_id: str):
    return jwt.encode({"user_id": user_id}, SECRET, algorithm="HS256")

def verify_token(token: str):
    return jwt.decode(token, SECRET, algorithms=["HS256"])