from typing import Annotated
from fastapi import FastAPI,Depends,HTTPException,status,Path,APIRouter
from pydantic import BaseModel, Field
import models
from sqlalchemy.orm import Session
from database import engine,SessionLocal
from models import Todos,Users
from routers.auth import get_current_user
from passlib.context import CryptContext

router=APIRouter(
    prefix='/users',
    tags=["Users"]
)

pwd_context=CryptContext(schemes=['bcrypt'],deprecated='auto')

class Passreq(BaseModel):
    old_pass:str
    new_pass:str=Field(min_length=1)

def get_db():
    db=SessionLocal()
    try:
        yield db
    
    finally:
        db.close()

db_dependency= Annotated[Session,Depends(get_db)]
user_dependency=Annotated[dict,Depends(get_current_user)]

@router.get('/users',status_code=status.HTTP_200_OK)
def get_the_user(user:user_dependency,db:db_dependency):
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="Failed Authentication")
    userdata=db.query(Users).filter(Users.id==user.get('id')).first()
    if not userdata:
        raise HTTPException(status_code=404,detail='Not found')
    return userdata

@router.put('/update',status_code=status.HTTP_204_NO_CONTENT)
def change_pass(user:user_dependency,db:db_dependency,req:Passreq):
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="Failed Authentication")
    
    user_model=db.query(Users).filter(Users.id==user.get('id')).first()

    if not user_model:
        raise HTTPException(status_code=404,detail='Not found')
    
    if not pwd_context.verify(req.old_pass,user_model.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Old pass is incorrect")
    
    #update pass
    user_model.hashed_password=pwd_context.hash(req.new_pass)
    db.add(user_model)
    db.commit()
    db.refresh(user_model)

@router.put('/update_phone_number/{num}',status_code=status.HTTP_200_OK)
def change_num(user:user_dependency,db:db_dependency,num:str):
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="Failed Authentication")
    
    user_model=db.query(Users).filter(Users.id==user.get('id')).first()
    user_model.phone_number=num

    db.add(user_model)
    db.commit()
    db.refresh(user_model)
    