from fastapi import FastAPI, Depends
from Matrix.routers import registration as registration_router
from database import Base, engine
from auth import oauth2_scheme

from Matrix.models import registration

Base.metadata.create_all(bind=engine)

app = FastAPI(title="SECUREREADER API", version="0.1.0")

app.include_router(registration_router.router)
app.include_router(registration_router.profile_router)
