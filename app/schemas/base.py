from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class InvestmentDB(BaseModel):
    id: int
    full_amount: int
    invested_amount: int
    fully_invested: bool
    create_date: datetime
    close_date: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)
