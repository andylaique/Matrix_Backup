from fastapi import FastAPI, Depends
from secure_reader.routers import registration as registration_router, metrics as metrics_router
from database import Base, engine
from auth import oauth2_scheme

from secure_reader.models.registration import Registration
from secure_reader.models.metrics import Metrics

Base.metadata.create_all(bind=engine)

app = FastAPI(title="SECUREREADER API", version="0.1.0")

app.include_router(registration_router.router)
app.include_router(registration_router.profile_router)
app.include_router(metrics_router.router)