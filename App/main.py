from fastapi import FastAPI, Depends
from routers import books, student, issued_books, auth
import models
from database import SessionLocal, engine

models.Base.metadata.create_all(bind=engine)

app = FastAPI()
app.include_router(books.router)
app.include_router(student.router)
app.include_router(issued_books.router)
app.include_router(auth.router)

@app.get("/routes")
def get_all_routes():
    routes = []
    for route in app.routes:
        routes.append({
            "path": route.path,
            "name": route.name,
            "methods": list(route.methods) if hasattr(route, "methods") else []
        })
    return routes


