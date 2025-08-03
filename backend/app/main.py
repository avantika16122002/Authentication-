from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from fastapi.middleware.cors import CORSMiddleware
from . import models, schemas, crud, auth, database
from jose import JWTError, jwt

models.Base.metadata.create_all(bind=database.engine)

app = FastAPI()

# Allow frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Change in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, auth.SECRET_KEY, algorithms=[auth.ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    user = crud.get_user_by_username(db, username)
    if user is None:
        raise credentials_exception
    return user

# User registration
@app.post("/register", response_model=schemas.User)
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = crud.get_user_by_username(db, user.username)
    if db_user:
        raise HTTPException(status_code=400, detail="Username already registered")
    db_email = crud.get_user_by_email(db, user.email)
    if db_email:
        raise HTTPException(status_code=400, detail="Email already registered")
    return crud.create_user(db, user)

# User login
@app.post("/token", response_model=schemas.Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = crud.get_user_by_username(db, form_data.username)
    if not user or not auth.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=400, detail="Incorrect username or password")
    access_token = auth.create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer"}

# Get current user info
@app.get("/users/me", response_model=schemas.User)
def read_users_me(current_user: models.User = Depends(get_current_user)):
    return current_user

# Update user
@app.patch("/users/me", response_model=schemas.User)
def update_users_me(user_update: schemas.UserUpdate, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    return crud.update_user(db, current_user, user_update)

# Delete user
@app.delete("/users/me")
def delete_user_me(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    crud.delete_user(db, current_user)
    return {"detail": "User deleted"}

# List user's firms
@app.get("/firms", response_model=list[schemas.Firm])
def list_firms(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    return crud.get_firms_by_user(db, current_user.id)

# Create firm
@app.post("/firms", response_model=schemas.Firm)
def create_firm(firm: schemas.FirmCreate, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    return crud.create_firm(db, firm, current_user.id)

# Update firm
@app.patch("/firms/{firm_id}", response_model=schemas.Firm)
def update_firm(firm_id: int, firm_update: schemas.FirmUpdate, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    db_firm = crud.get_firm(db, firm_id)
    if not db_firm or db_firm.owner_id != current_user.id:
        raise HTTPException(status_code=404, detail="Firm not found")
    return crud.update_firm(db, db_firm, firm_update)

# Delete firm
@app.delete("/firms/{firm_id}")
def delete_firm(firm_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    db_firm = crud.get_firm(db, firm_id)
    if not db_firm or db_firm.owner_id != current_user.id:
        raise HTTPException(status_code=404, detail="Firm not found")
    crud.delete_firm(db, db_firm)
    return {"detail": "Firm deleted"}