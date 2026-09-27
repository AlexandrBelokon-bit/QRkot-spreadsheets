from sqlalchemy import Column, Integer, String, Text

from app.core.db import Base
from app.models.base import InvestmentMixin


class CharityProject(InvestmentMixin, Base):
    __tablename__ = 'charityproject'

    id = Column(Integer, primary_key=True)
    name = Column(String(100), unique=True, nullable=False)
    description = Column(Text, nullable=False)
