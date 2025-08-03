from sqlalchemy.orm import Session
from . import models, schemas
from .auth import get_password_hash

# USER
def get_user_by_username(db: Session, username: str):
    return db.query(models.User).filter(models.User.username == username).first()

def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()

def get_user(db: Session, user_id: int):
    return db.query(models.User).filter(models.User.id == user_id).first()

def create_user(db: Session, user: schemas.UserCreate):
    hashed_password = get_password_hash(user.password)
    db_user = models.User(username=user.username, email=user.email, hashed_password=hashed_password)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def update_user(db: Session, db_user: models.User, user_update: schemas.UserUpdate):
    if user_update.username:
        db_user.username = user_update.username
    if user_update.email:
        db_user.email = user_update.email
    if user_update.password:
        db_user.hashed_password = get_password_hash(user_update.password)
    db.commit()
    db.refresh(db_user)
    return db_user

def delete_user(db: Session, db_user: models.User):
    db.delete(db_user)
    db.commit()

# FIRM
def get_firms_by_user(db: Session, user_id: int):
    return db.query(models.Firm).filter(models.Firm.owner_id == user_id).all()

def get_firm(db: Session, firm_id: int):
    return db.query(models.Firm).filter(models.Firm.id == firm_id).first()

def create_firm(db: Session, firm: schemas.FirmCreate, user_id: int):
    db_firm = models.Firm(**firm.dict(), owner_id=user_id)
    db.add(db_firm)
    db.commit()
    db.refresh(db_firm)
    return db_firm

def update_firm(db: Session, db_firm: models.Firm, firm_update: schemas.FirmUpdate):
    if firm_update.name is not None:
        db_firm.name = firm_update.name
    if firm_update.description is not None:
        db_firm.description = firm_update.description
    db.commit()
    db.refresh(db_firm)
    return db_firm

def delete_firm(db: Session, db_firm: models.Firm):
    db.delete(db_firm)
    db.commit()