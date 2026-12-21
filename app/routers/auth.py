from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.models import User
from app.database import get_db
from app.schemas.user import UserCreate, UserResponse ,UserLogin ,TokenResponse
from app.services.auth import register_user,user_login
from app.dependencies import get_current_user

router = APIRouter(prefix="/auth", tags=["Authentication"])


# Registers a new user and returns their public details.
@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    new_user = register_user(user_data, db)

    if new_user is None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email is already registered"
        )

    return new_user

@router.post("/login",response_model=TokenResponse,status_code=status.HTTP_200_OK)
def login(login_data: UserLogin,db:Session = Depends(get_db)):
    result =  user_login(login_data,db)

    if result is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    token,user = result

    return {"access_token":token,
            "token_type":"bearer",
            "user": user
            }



@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user
