from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.validators import (
    check_charity_project_exists,
    check_name_duplicate,
    check_project_before_delete,
    check_project_before_update,
)
from app.core.db import get_async_session
from app.core.user import current_superuser
from app.crud import charity_project_crud
from app.schemas import (
    CharityProjectCreate,
    CharityProjectDB,
    CharityProjectUpdate,
)
from app.services import close_object, investment_process

router = APIRouter()


@router.post(
    '/',
    response_model=CharityProjectDB,
    dependencies=[Depends(current_superuser)],
    summary='Создать благотворительный проект',
)
async def create_charity_project(
    project_in: CharityProjectCreate,
    session: AsyncSession = Depends(get_async_session),
):
    await check_name_duplicate(project_in.name, session)

    new_project = await charity_project_crud.create(
        project_in,
        session,
    )

    return await investment_process(new_project, session)


@router.get(
    '/',
    response_model=List[CharityProjectDB],
    summary='Получить список проектов',
)
async def get_all_charity_projects(
    session: AsyncSession = Depends(get_async_session),
):
    return await charity_project_crud.get_multi(session)


@router.patch(
    '/{project_id}',
    response_model=CharityProjectDB,
    dependencies=[Depends(current_superuser)],
    summary='Изменить благотворительный проект',
)
async def update_charity_project(
    project_id: int,
    project_in: CharityProjectUpdate,
    session: AsyncSession = Depends(get_async_session),
):
    project = await check_charity_project_exists(
        project_id,
        session,
    )

    check_project_before_update(project, project_in)

    if project_in.name is not None and project_in.name != project.name:
        await check_name_duplicate(project_in.name, session)

    project = await charity_project_crud.update(
        project,
        project_in,
        session,
    )

    if project.invested_amount == project.full_amount:
        close_object(project)

    await session.commit()
    await session.refresh(project)

    return project


@router.delete(
    '/{project_id}',
    response_model=CharityProjectDB,
    dependencies=[Depends(current_superuser)],
    summary='Удалить благотворительный проект',
)
async def delete_charity_project(
    project_id: int,
    session: AsyncSession = Depends(get_async_session),
):
    project = await check_charity_project_exists(
        project_id,
        session,
    )

    check_project_before_delete(project)

    project = await charity_project_crud.remove(
        project,
        session,
    )

    await session.commit()

    return project
