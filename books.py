from fastapi import Body,FastAPI
app=FastAPI()

BOOKS=[
    {'title':'title one','author':'one','category':'science'},
    {'title':'title two','author':'two','category':'arts'},
    {'title':'title three','author':'three','category':'arts'},
    {'title':'title four','author':'four','category':'commerce'},
    {'title':'title five','author':'five','category':'science'},
    {'title':'title six','author':'six','category':'science'},
]

@app.get("/books")

def read_allBooks():
    return BOOKS

@app.get("/books/{book_title}")
def read_book(book_title:str):
    for book in BOOKS:
        if book.get('title').casefold()==book_title.casefold():
            return book
    
    return ("ERROR")

@app.get("/books/by_category/")
def read_byCategory(category:str):
    books_to_return=[]
    for book in BOOKS:
        if book.get('category').casefold()==category.casefold():
            books_to_return.append(book)
    
    return books_to_return

@app.get("/books/{author}/category")
def read_author_category(author:str,category:str):
    res=[]
    for book in BOOKS:
        if book.get('author').casefold()==author.casefold() and \
        book.get('category').casefold()==category.casefold():
            res.append(book)

    return res

@app.post("/books/create_book")
def create_newbook(newBook=Body()):
    BOOKS.append(newBook)
    return {"message": "Book added successfully", "book": newBook}

@app.put("/books/update_book/{book_title}")
def update_book(book_title:str,updated_book=Body()):
    for i in range(len(BOOKS)):
        if BOOKS[i].get("title").casefold()== book_title.casefold():
            BOOKS[i]=updated_book

@app.delete("/books/delete/{book_title}")
def delete_book(book_title:str):
    for i in range(len(BOOKS)):
        if BOOKS[i].get("title").casefold() == book_title.casefold():
            BOOKS.pop(i)
            break