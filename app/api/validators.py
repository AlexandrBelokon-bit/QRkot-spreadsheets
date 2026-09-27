from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.constants import (
    PROJECT_AMOUNT_ERROR,
    PROJECT_CLOSED_ERROR,
    PROJECT_DELETE_ERROR,
    PROJECT_NAME_DUPLICATE,
    PROJECT_NOT_FOUND,
)
from app.crud import charity_project_crud
from app.models import CharityProject
from app.schemas import CharityProjectUpdate


async def check_charity_project_exists(
    project_id: int,
    session: AsyncSession,
) -> CharityProject:
    project = await charity_project_crud.get(project_id, session)

    if project is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=PROJECT_NOT_FOUND,
        )

    return project


async def check_name_duplicate(
    project_name: str,
    session: AsyncSession,
) -> None:
    project = await charity_project_crud.get_by_name(
        project_name,
        session,
    )

    if project is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=PROJECT_NAME_DUPLICATE,
        )


def check_project_before_delete(
    project: CharityProject,
) -> None:
    if project.invested_amount > 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=PROJECT_DELETE_ERROR,
        )


def check_project_before_update(
    project: CharityProject,
    project_in: CharityProjectUpdate,
) -> None:
    if project.fully_invested:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=PROJECT_CLOSED_ERROR,
        )

    new_amount = project_in.full_amount

    if new_amount is not None and new_amount < project.invested_amount:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=PROJECT_AMOUNT_ERROR,
        )
