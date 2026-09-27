from sqlalchemy import Column, ForeignKey, Integer, Text

from app.core.db import Base
from app.models.base import InvestmentMixin


class Donation(InvestmentMixin, Base):
    __tablename__ = 'donation'

    id = Column(Integer, primary_key=True)
    user_id = Column(
        Integer,
        ForeignKey('user.id'),
        nullable=False,
    )
    comment = Column(Text)
