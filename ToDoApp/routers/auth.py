from datetime import datetime, timedelta
from typing import Annotated
from fastapi import APIRouter, Depends,status,HTTPException
from pydantic import BaseModel,Field
from database import SessionLocal
from sqlalchemy.orm import Session
from models import Users
from passlib.context import CryptContext
from fastapi.security import OAuth2PasswordRequestForm,OAuth2PasswordBearer
from jose import JWTError, jwt


router=APIRouter(
    prefix='/auth',
    tags=['Authentication']
)

SECRET_KEY='bb3a35ff830607943efe469c5e9b46858ee9aae490fd245d780b833206765952'
ALGORITHM='HS256'

pwd_context=CryptContext(schemes=['bcrypt'],deprecated='auto')
oauth2_bearer=OAuth2PasswordBearer(tokenUrl="/auth/token")

def get_db():
    db=SessionLocal()
    try:
        yield db
    finally:
        db.close()

db_dependency=Annotated[Session,Depends(get_db)]

class user_req(BaseModel):
    username:str
    first_name:str
    last_name:str
    email:str
    password:str=Field(min_length=1)
    role:str
    phone_number:str=Field(min_length=1)

class Token(BaseModel):
    access_token:str
    token_type:str

def verify_pass(password:str,hash_pass:str):
    return pwd_context.verify(password,hash_pass)

def authenticate_user(username:str,password:str,db):
    user=db.query(Users).filter(Users.username==username).first()
    if not user:
        return False
    verified=verify_pass(password,user.hashed_password)
    if not verified:
        return False
    return user


def create_access_token(data:dict,expires_delta:timedelta):
    to_encode=data.copy()
    expire=datetime.utcnow()+expires_delta
    to_encode.update({"exp":expire})
    return jwt.encode(to_encode,SECRET_KEY,algorithm=ALGORITHM)

def get_current_user(token:Annotated[str,Depends(oauth2_bearer)]):
    try:
        payload=jwt.decode(token,SECRET_KEY,algorithms=[ALGORITHM])
        user_name:str=payload.get('sub')
        user_id:int=payload.get('id')
        user_role:str=payload.get('role')
        
        if user_name is None or user_id is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED ,detail="Invalid token")
        
        return {'username':user_name, 'id':user_id,'role':user_role}
    
    except JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED ,detail="Invalid token")


@router.post("/createUser",status_code=status.HTTP_201_CREATED)
def create_user(req:user_req,db:db_dependency):
    user_model=Users(
        username=req.username,
        first_name=req.first_name,
        last_name=req.last_name,
        email=req.email,
        hashed_password=pwd_context.hash(req.password),
        role=req.role,
        is_active=True,
        phone_number=req.phone_number
    )
    db.add(user_model)
    db.commit()
    db.refresh(user_model)
    return user_model

@router.post("/token",response_model=Token,status_code=status.HTTP_201_CREATED)
def create_accesstoken(form_data:Annotated[OAuth2PasswordRequestForm,Depends()],db:db_dependency):
    verified_user=authenticate_user(form_data.username,form_data.password,db)
    if not verified_user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED ,detail="Invalid token")
    
    token=create_access_token(
        data={'sub':verified_user.username, 'id':verified_user.id,'role':verified_user.role},
        expires_delta=timedelta(minutes=20)
        )

    return {'access_token':token,'token_type':'bearer'}
    