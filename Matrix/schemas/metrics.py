from datetime import datetime
from pydantic import BaseModel, ConfigDict
from typing import Optional

class MetricsCreate(BaseModel):
    comments_purified: int
    images_described: int 
    user_id: int

class MetricsUpdate(BaseModel):
    comments_purified: Optional[int] = None
    images_described: Optional[int] = None
    user_id: Optional[int] = None

class MetricsRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    met_id: int
    comments_purified: int
    images_described: int 
    user_id: int
    datetimestamp: datetime
