from typing import Optional

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    PositiveInt,
    field_validator,
)

from app.schemas.base import InvestmentDB


class CharityProjectCreate(BaseModel):
    name: str = Field(..., min_length=5, max_length=100)
    description: str = Field(..., min_length=10)
    full_amount: PositiveInt

    model_config = ConfigDict(extra='forbid')


class CharityProjectUpdate(BaseModel):
    name: Optional[str] = Field(
        default=None,
        min_length=5,
        max_length=100,
    )
    description: Optional[str] = Field(
        default=None,
        min_length=10,
    )
    full_amount: Optional[PositiveInt] = None

    model_config = ConfigDict(extra='forbid')

    @field_validator('name', 'description', 'full_amount')
    @classmethod
    def fields_cannot_be_null(cls, value):
        if value is None:
            raise ValueError('Поле не может принимать значение null.')
        return value


class CharityProjectDB(InvestmentDB):
    name: str
    description: str
