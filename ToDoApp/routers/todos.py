from typing import Annotated
from fastapi import FastAPI,Depends,HTTPException,status,Path,APIRouter
from pydantic import BaseModel, Field
import models
from sqlalchemy.orm import Session
from database import engine,SessionLocal
from models import Todos
from routers.auth import get_current_user

router=APIRouter(
    tags=["Todo"]
)


def get_db():
    db=SessionLocal()
    try:
        yield db
    
    finally:
        db.close()

db_dependency= Annotated[Session,Depends(get_db)]
user_dependency=Annotated[dict,Depends(get_current_user)]

class todo_req(BaseModel):
    title:str=Field(min_length=3)
    description:str=Field(min_length=3,max_length=100)
    priority:int=Field(gt=0,lt=6)
    complete:bool=False


@router.get("/",status_code=status.HTTP_200_OK)
def read_todos(user:user_dependency,db:db_dependency):
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="Failed Authentication")
    
    alldata=db.query(Todos).filter(Todos.owner_id==user.get('id')).all()
    return alldata

@router.post("/todos",status_code=status.HTTP_201_CREATED)
def create_todo(user:user_dependency,db:db_dependency,req:todo_req):

    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="Failed Authentication")
    
    todo_model= Todos(**req.dict(),owner_id=user.get('id'))

    db.add(todo_model)
    db.commit()
    db.refresh(todo_model)
    return todo_model  #its for showing with id in the response body


@router.get("/todos/{todo_id}",status_code=status.HTTP_200_OK)
def readbyid(user:user_dependency,db:db_dependency,todo_id:int=Path(gt=0)):
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="Failed Authentication")
    todo_model=db.query(Todos).filter(Todos.id==todo_id).filter(Todos.owner_id==user.get('id')).first()
    if not todo_model:
        raise HTTPException(status_code=404,detail='ID not found')
    return todo_model

@router.put("/todos/{todo_id}",status_code=status.HTTP_204_NO_CONTENT)
def modify_todo(user:user_dependency,db:db_dependency,update_req:todo_req,todo_id:int=Path(gt=0)):
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="Failed Authentication")
    todo_model=db.query(Todos).filter(Todos.id==todo_id).filter(Todos.owner_id==user.get('id')).first()

    if not todo_model:
        raise HTTPException(status_code=404,detail='Not Found')
    
    #update
    todo_model.title=update_req.title
    todo_model.description=update_req.description
    todo_model.priority=update_req.priority
    todo_model.complete=update_req.complete

    db.add(todo_model)
    db.commit()
    db.refresh(todo_model)

@router.delete("/todos/{todo_id}",status_code=status.HTTP_204_NO_CONTENT)
def delete_todo(user:user_dependency,db:db_dependency,todo_id:int=Path(gt=0)):
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="Failed Authentication")
    
    todo_model=db.query(Todos).filter(Todos.id==todo_id).filter(Todos.owner_id==user.get('id')).first()

    if not todo_model:
        raise HTTPException(status_code=404,detail="not found")
    
    db.delete(todo_model)
    db.commit()