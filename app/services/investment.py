from datetime import datetime
from typing import Type, Union

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import CharityProject, Donation


InvestmentObject = Union[CharityProject, Donation]
InvestmentModel = Type[InvestmentObject]


def close_object(obj: InvestmentObject) -> None:
    obj.invested_amount = obj.full_amount
    obj.fully_invested = True
    obj.close_date = datetime.now()


async def investment_process(
    new_obj: InvestmentObject,
    session: AsyncSession,
) -> InvestmentObject:
    source_model: InvestmentModel

    if isinstance(new_obj, CharityProject):
        source_model = Donation
    else:
        source_model = CharityProject

    open_objects = await session.execute(
        select(source_model)
        .where(source_model.fully_invested.is_(False))
        .order_by(source_model.create_date, source_model.id)
    )

    for open_obj in open_objects.scalars().all():
        new_obj_balance = (
            new_obj.full_amount - new_obj.invested_amount
        )
        open_obj_balance = (
            open_obj.full_amount - open_obj.invested_amount
        )

        investment_amount = min(
            new_obj_balance,
            open_obj_balance,
        )

        new_obj.invested_amount += investment_amount
        open_obj.invested_amount += investment_amount

        if open_obj.invested_amount == open_obj.full_amount:
            close_object(open_obj)

        if new_obj.invested_amount == new_obj.full_amount:
            close_object(new_obj)
            break

    await session.commit()
    await session.refresh(new_obj)

    return new_obj
