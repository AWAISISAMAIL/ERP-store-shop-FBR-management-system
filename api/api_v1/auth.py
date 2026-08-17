from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from core.database import get_db
from core.deps import get_current_user
from schemas.user import UserCreate, UserOut
from schemas.auth import Token, PasswordReset
from services.auth_service import create_owner, authenticate_user, reset_password
from models.user import User

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/register-owner", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def register_owner(user_data: UserCreate, db: Session = Depends(get_db)):
    """First-time owner registration. Only works if no owner exists."""
    try:
        owner = create_owner(
            db,
            username=user_data.username,
            password=user_data.password,
            full_name=user_data.full_name
        )
        return owner
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/login", response_model=Token)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    """OAuth2 compatible token login, accepts form-data."""
    try:
        user, token = authenticate_user(
            db,
            username=form_data.username,
            password=form_data.password
        )
        return {"access_token": token, "token_type": "bearer"}
    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))

@router.post("/reset-password", response_model=UserOut)
def reset_password_endpoint(reset_data: PasswordReset, db: Session = Depends(get_db)):
    """Reset password using Master Key."""
    try:
        user = reset_password(db, reset_data)
        return user
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

# ===== NEW: Get Current User Info =====
@router.get("/me", response_model=UserOut)
def read_current_user(current_user: User = Depends(get_current_user)):
    """Return details of the currently logged-in user."""
    return current_user