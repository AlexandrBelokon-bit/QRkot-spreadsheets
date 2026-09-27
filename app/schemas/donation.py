from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, PositiveInt

from app.schemas.base import InvestmentDB


class DonationCreate(BaseModel):
    full_amount: PositiveInt
    comment: Optional[str] = None

    model_config = ConfigDict(extra='forbid')


class DonationDBShort(BaseModel):
    id: int
    full_amount: int
    comment: Optional[str] = None
    create_date: datetime

    model_config = ConfigDict(from_attributes=True)


class DonationDB(InvestmentDB):
    user_id: int
    comment: Optional[str] = None
