from typing import Optional
from fastapi import FastAPI,Body,Path,Query,HTTPException,status
from pydantic import BaseModel,Field
app=FastAPI()

class Book:
    id=int
    title=str
    author=str
    description=str
    rating=int

    def __init__(self,id,title,author,description,rating):
        self.id=id
        self.title=title
        self.author=author
        self.description=description
        self.rating=rating

class book_req(BaseModel):
    id: Optional[int]=Field(None,description="id is not needed")
    title:str = Field(min_length=1)
    author:str =Field(min_length=1)
    description:str = Field(min_length=1,max_length=100)
    rating:int = Field(ge=0,le=5)

    class Config:
        json_schema_extra={
            'example':{
                'title':'A new book',
                'author':'hamim',
                'description':'hahahaha',
                'rating': 4
            }
        }
        

# Create 5 book objects
book1 = Book(1, "Book One", "Author A", "A science book", 5)
book2 = Book(2, "Book Two", "Author B", "An arts book", 4)
book3 = Book(3, "Book Three", "Author C", "A commerce book", 3)
book4 = Book(4, "Book Four", "Author D", "Another science book", 5)
book5 = Book(5, "Book Five", "Author E", "A history book", 4)

BOOKS=[book1,book2,book3,book4,book5]

@app.get("/books",status_code=status.HTTP_200_OK)
def read_all_books():
    return BOOKS

@app.post("/create_books",status_code=status.HTTP_201_CREATED)
def create_book(book:book_req):
    new_book=Book(**book.dict())
    BOOKS.append(find_bookID(new_book))

def find_bookID(book:Book):
    book.id = BOOKS[-1].id+1 if BOOKS else 1
    return book


@app.get("/books/byrating",status_code=status.HTTP_200_OK)
def filterByrating(rating:int=Query(ge=0,le=5)):
    found=[]
    for book in BOOKS:
        if book.rating==rating:
            found.append(book)
    
    return found

@app.put("/books/update_book",status_code=status.HTTP_204_NO_CONTENT)
def update(book:book_req):
    flg=False
    for i in range(len(BOOKS)):
        if book.id==BOOKS[i].id:
            BOOKS[i]=Book(**book.dict())
            flg=True

    if not flg:
        raise HTTPException(status_code=404,detail='not found')
    


@app.delete("/books/deletebook",status_code=status.HTTP_204_NO_CONTENT)
def delbook(bookid:int=Query(gt=0)):
    flg=False
    for i in range(len(BOOKS)):
        if bookid==BOOKS[i].id:
            BOOKS.pop(i)
            flg=True
            break
    if not flg:
        raise HTTPException(status_code=404,detail='not found')


@app.get("/book{book_id}",status_code=status.HTTP_200_OK)
def search_bookID(book_id:int=Path(gt=0)):
    for book in BOOKS:
        if book_id==book.id :
            return book
    
    raise HTTPException(status_code=404,detail='Not found')