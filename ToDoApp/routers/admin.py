from typing import Annotated
from fastapi import FastAPI,Depends,HTTPException,status,Path,APIRouter
from pydantic import BaseModel, Field
import models
from sqlalchemy.orm import Session
from database import engine,SessionLocal
from models import Todos, Users
from routers.auth import get_current_user

router=APIRouter(
    prefix='/admin',
    tags=["Admin"]
)


def get_db():
    db=SessionLocal()
    try:
        yield db
    
    finally:
        db.close()

db_dependency= Annotated[Session,Depends(get_db)]
user_dependency=Annotated[dict,Depends(get_current_user)]


@router.get('/todo',status_code=status.HTTP_200_OK)
def readalltodos(user:user_dependency,db:db_dependency):
    if user is None or user.get('role')!= 'admin':
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail='Authorization failed')
    
    return db.query(Todos).all()

@router.delete('/delete/{todo_id}',status_code=status.HTTP_204_NO_CONTENT)
def delete_todo(user:user_dependency,db:db_dependency,todo_id:int=Path(gt=0)):
    if user is None or user.get('role')!= 'admin':
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail='Authorization failed')
    
    todo_model=db.query(Todos).filter(Todos.id==todo_id).first()

    if not todo_model:
        raise HTTPException(status_code=404,detail='Not found')
    
    db.delete(todo_model)
    db.commit()

    