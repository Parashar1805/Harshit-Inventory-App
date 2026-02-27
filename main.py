from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from models import Product  #Import Product class from models.py
from database import session,engine
import database_models
from sqlalchemy.orm import Session

app=FastAPI()               #Create FastAPI application instance

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"]
)

database_models.Base.metadata.create_all(bind=engine)

  
@app.get("/")               #Root endpoint (home route)
def greet():
    return "welcome to learn fastAPI"


# In-memory list acting like a database
products = [
    Product(id=1, name="Phone", description="A smartphone", price=699.99, quantity=50),
    Product(id=2, name="Laptop", description="A powerful laptop", price=999.99, quantity=30),
    Product(id=5, name="Pen", description="A blue ink pen", price=1.99, quantity=100),
    Product(id=6, name="Table", description="A wooden table", price=199.99, quantity=20),
]

def get_db():
    db=session()
    try:
        yield db
    finally:
        db.close()    

def init_db():
    db=session()
    count=db.query(database_models.Product).count
    if count==0:
        for product in products:
            db.add(database_models.Product(**product.model_dump()))
        db.commit()
init_db()

#dependency injection
# Returns list of Product objects
@app.get("/products")   #Endpoint to fetch all products
def get_all_products(db:Session=Depends(get_db)):
    db_products=db.query(database_models.Product).all()
    return db_products

#dependency injection for one product
@app.get("/products/{id}")
def get_product_by_id(id:int,db:Session=Depends(get_db)):
    db_product=db.query(database_models.Product).filter(database_models.Product.id==id).first()
    if db_product:
        return db_product
    return "product not found"


#dependency injectyion->POST
@app.post("/products")
def add_product(product:Product,db:Session=Depends(get_db)):
    db.add(database_models.Product(**product.model_dump()))
    db.commit() #required otherwise data not get updated in database
    return product

# dependency injection->
@app.put("/products/{id}")
def update_product(id:int,product:Product,db:Session=Depends(get_db)):
    db_product=db.query(database_models.Product).filter(database_models.Product.id==id).first()
    if db_product:
        db_product.name=product.name
        db_product.description=product.description
        db_product.price=product.price
        db_product.quantity=product.quantity
        db.commit()
        return "Product updated"
    else:        
        return "No Product found"   

#dependency injection->delete
@app.delete("/products")
def delete_product(id:int,db:Session=Depends(get_db)):
    db_product=db.query(database_models.Product).filter(database_models.Product.id==id).first()
    if db_product:
        db.delete(db_product)
        db.commit()
    else:
        return "Product not found" 


"""
#/product → Always returns the first product, no id input.
@app.get("/product")
def get_product_by_id():
    return products[0]

#/product/{id} (index method) → Returns product using list position (id-1), works only if list order matches ids.
@app.get("/product/{id}")
def get_product_by_id(id:int):
    return products[id-1]

#/product/{id} (loop search) → Finds product by matching its actual id, safest and most realistic approach.
@app.get("/product/{id}")
def get_product_by_id(id:int):
    for product in products:
        if product.id==id:
            return product
    return "product not found"

# /product (POST) → Adds a new product to the list (create operation)
@app.post("/product")
def add_product(product:Product):
    products.append(product)
    return product

# /product (PUT) → Updates product with matching id (replace operation)
@app.put("/product")
def update_product(id:int,product:Product):
    for i in range(len(products)):
        if products[i].id==id:
            products[i]=product
            return "Product Added successfully"
    return "No Product found"   


# /product (DELETE) → Deletes product with matching id (remove operation)
@app.delete("/product")
def delete_product(id:int):
    for i in range(len(products)):
        if products[i].id==id:
            del products[i]
            return "Product deleted"
    return "Product not found"    

"""