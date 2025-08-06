from fastapi import FastAPI
from app.database import engine
from app.models import create_tables
from app.admin import setup_admin
from app.routes import router


app = FastAPI(title="E-commerce Admin")
create_tables(engine)
setup_admin(app, engine)
app.include_router(router)


@app.get("/")
def read_root():
    return {"message": "Hello ! "}
