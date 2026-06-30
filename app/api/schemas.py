from pydantic import BaseModel, ConfigDict
from datetime import datetime

class DocumentOut(BaseModel):
    id: str
    rubrics: list[str]
    text: str
    created_date: datetime

    model_config = ConfigDict(from_attributes=True)
