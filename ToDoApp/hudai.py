from passlib.context import CryptContext

pwd_context=CryptContext(schemes=['bcrypt'],deprecated='auto')

def hashed_pass(password:str):
    pwd=pwd_context.hash(password)
    return pwd


# print(hashed_pass("pass123"))

def verify_pass(password:str,hashed_pass:str):
    if not pwd_context.verify(password,hashed_pass):
        print("Incorrect")
    else:
        print("correct")

# hashed=hashed_pass("pass123")
verify_pass("pass123",hashed_pass("pass123"))