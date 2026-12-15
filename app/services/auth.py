from sqlalchemy.orm import Session
from app.models import User
from app.schemas.user import UserCreate,UserLogin,UserResponse
from app.security import hash_password,verify_password
from app.token import create_access_token


# Registers a new user after checking email uniqueness and hashing the password.
def register_user(user_data: UserCreate, db: Session):
    existing_user = db.query(User).filter(
        User.email == user_data.email
    ).first()

    if existing_user:
        return None

    hashed_password = hash_password(user_data.password)

    new_user = User(
        username=user_data.username,
        email=user_data.email,
        password_hash=hashed_password
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user

def user_login(login_data: UserLogin,db: Session):

    existing_user = db.query(User).filter(
            User.email == login_data.email
        ).first()

    if not existing_user:
        return None

    
    password_check = verify_password(login_data.password,existing_user.password_hash)
    if not password_check:
        return None
    jwt_token = create_access_token({"sub":str(existing_user.id)})
    return jwt_token,existing_user
