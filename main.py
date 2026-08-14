from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from secure_reader.limiter import limiter
from secure_reader.routers import registration as registration_router, metrics as metrics_router
from database import Base, engine
from auth import oauth2_scheme

from secure_reader.models.registration import Registration
from secure_reader.models.metrics import Metrics
from secure_reader.models.pending_admin import PendingAdmin
from secure_reader.routers import pending_admin as pending_admin_router

#Base.metadata.create_all(bind=engine)

secure_reader = FastAPI(title="SECUREREADER API", version="0.1.0")
secure_reader.state.limiter = limiter
secure_reader.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)


origins = [
    "http://localhost:3000",  
    "http://localhost:3001",  
    "http://127.0.0.1:3000", 
]

secure_reader.add_middleware(
    CORSMiddleware,
    allow_origins=origins,         
    allow_credentials=True,        
    allow_methods=["*"],           
    allow_headers=["*"],           
)


secure_reader.include_router(registration_router.router)
secure_reader.include_router(registration_router.profile_router)
secure_reader.include_router(metrics_router.router)
secure_reader.include_router(pending_admin_router.router)
