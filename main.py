from fastapi import FastAPI
from routers import registration, metrics
from database import Base, engine

import models

Base.metadata.create_all(bind=engine)

app = FastAPI(title="SECUREREADER API", version="0.1.0")

app.include_router(registration.router)
app.include_router(metrics.router)
