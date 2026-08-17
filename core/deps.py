from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from core.database import get_db
from core.security import verify_access_token
from models.user import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")

def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> User:
    """Decode JWT and return current user."""
    payload = verify_access_token(token)
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    username: str = payload.get("sub")
    if username is None:
        raise HTTPException(status_code=401, detail="Token missing username")
    
    user = db.query(User).filter(
        User.username == username,
        User.deleted_at == None
    ).first()
    if user is None or not user.is_active:
        raise HTTPException(status_code=401, detail="User inactive or deleted")
    return user

def get_current_owner(current_user: User = Depends(get_current_user)) -> User:
    """Restrict endpoint to owner only."""
    if current_user.role != "owner":
        raise HTTPException(status_code=403, detail="Owner privileges required")
    return current_user