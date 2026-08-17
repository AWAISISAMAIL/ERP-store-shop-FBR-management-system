from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from core.security import verify_password, get_password_hash, create_access_token
from models.user import User
from models.employee import Employee
from models.login_attempt import LoginAttempt
from core.config import settings
from schemas.auth import PasswordReset
from schemas.employee import EmployeeCreate


def get_user_by_username(db: Session, username: str):
    """Fetch user by username, ignoring soft-deleted."""
    return db.query(User).filter(
        User.username == username,
        User.deleted_at == None
    ).first()


def create_owner(db: Session, username: str, password: str, full_name: str):
    """Create the first owner. Only allowed if no owner exists."""
    existing_owner = db.query(User).filter(
        User.role == "owner",
        User.deleted_at == None
    ).first()
    if existing_owner:
        raise ValueError("Owner already exists")
    
    hashed_pw = get_password_hash(password)
    owner = User(
        username=username.lower().strip(),
        hashed_password=hashed_pw,
        full_name=full_name.strip(),
        role="owner",
        is_active=True
    )
    db.add(owner)
    db.commit()
    db.refresh(owner)
    return owner


def record_login_attempt(db: Session, username: str, success: bool):
    """Log login attempt."""
    attempt = LoginAttempt(
        username=username.lower().strip(),
        success=success,
        attempt_time=datetime.utcnow()
    )
    db.add(attempt)
    db.commit()


def authenticate_user(db: Session, username: str, password: str):
    """Authenticate user with rate limiting."""
    username = username.lower().strip()
    five_min_ago = datetime.utcnow() - timedelta(minutes=5)

    failed_count = db.query(LoginAttempt).filter(
        LoginAttempt.username == username,
        LoginAttempt.success == False,
        LoginAttempt.attempt_time >= five_min_ago
    ).count()

    if failed_count >= 5:
        last_failed = db.query(LoginAttempt).filter(
            LoginAttempt.username == username,
            LoginAttempt.success == False
        ).order_by(LoginAttempt.attempt_time.desc()).first()
        if last_failed:
            lock_until = last_failed.attempt_time + timedelta(minutes=5)
            if datetime.utcnow() < lock_until:
                remaining = (lock_until - datetime.utcnow()).seconds // 60 + 1
                raise ValueError(f"Account locked. Try again in {remaining} minutes")
    
    user = get_user_by_username(db, username)
    if not user or not verify_password(password, user.hashed_password):
        record_login_attempt(db, username, success=False)
        raise ValueError("Invalid username or password")
    
    if not user.is_active:
        raise ValueError("Account is deactivated")
    
    record_login_attempt(db, username, success=True)
    access_token = create_access_token(data={
        "sub": user.username,
        "user_id": user.id,
        "role": user.role
    })
    return user, access_token


def reset_password(db: Session, reset_data: PasswordReset):
    """Reset password using master key."""
    if reset_data.master_key != settings.MASTER_KEY:
        raise ValueError("Invalid master key")
    
    user = get_user_by_username(db, reset_data.username)
    if not user:
        raise ValueError("User not found")
    
    user.hashed_password = get_password_hash(reset_data.new_password)
    db.commit()
    return user


def create_employee(db: Session, emp_data: EmployeeCreate, created_by: int):
    """Owner creates a new employee."""
    # Check if username already taken
    existing_user = get_user_by_username(db, emp_data.username)
    if existing_user:
        raise ValueError("Username already exists")
    
    # Create user (employee role)
    hashed_pw = get_password_hash(emp_data.password)
    user = User(
        username=emp_data.username.lower().strip(),
        hashed_password=hashed_pw,
        full_name=emp_data.full_name.strip(),
        role="employee",
        is_active=True,
        created_by=created_by
    )
    db.add(user)
    db.flush()
    
    # Create employee profile
    employee = Employee(
        user_id=user.id,
        phone=emp_data.phone,
        address=emp_data.address,
        status="active",
        created_by=created_by
    )
    db.add(employee)
    db.commit()
    db.refresh(employee)
    return employee, user