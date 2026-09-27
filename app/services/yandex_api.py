from datetime import datetime, timedelta
from io import BytesIO
from typing import Sequence

import xlsxwriter

from app.core.config import settings
from app.core.yandex_client import YandexDiskClient
from app.models import CharityProject


def format_time_delta(time_delta: timedelta) -> str:
    days = time_delta.days
    hours = time_delta.seconds // 3600
    minutes = (time_delta.seconds % 3600) // 60

    if days:
        return f'{days} дн. {hours} ч.'
    return f'{hours} ч. {minutes} мин.'


async def create_simple_report(
    projects: Sequence[CharityProject],
    yandex_client: YandexDiskClient,
) -> str:
    now = datetime.now()
    report_date = now.strftime(settings.report_format)
    title_date = now.strftime('%d.%m.%Y')

    filename = f'qrkot_report_{report_date}.xlsx'
    report_title = f'Отчёт от {title_date}'

    upload_url, file_path = await yandex_client.create_excel_file(filename)

    output = BytesIO()
    workbook = xlsxwriter.Workbook(output, {'in_memory': True})
    worksheet = workbook.add_worksheet('Закрытые проекты')

    title_format = workbook.add_format({
        'bold': True,
        'border': 1,
        'align': 'center',
        'valign': 'vcenter',
    })
    header_format = workbook.add_format({
        'bold': True,
        'bg_color': '#D9EAD3',
        'border': 1,
        'align': 'center',
        'valign': 'vcenter',
    })
    cell_format = workbook.add_format({
        'border': 1,
        'valign': 'top',
    })
    total_format = workbook.add_format({
        'bold': True,
        'border': 1,
    })

    worksheet.merge_range(
        0,
        0,
        0,
        2,
        report_title,
        title_format,
    )
    worksheet.write_row(
        1,
        0,
        ('Название проекта', 'Время сбора', 'Описание'),
        header_format,
    )

    for row, project in enumerate(projects, start=2):
        collection_time = project.close_date - project.create_date
        worksheet.write(row, 0, project.name, cell_format)
        worksheet.write(
            row, 1, format_time_delta(collection_time), cell_format
        )
        worksheet.write(row, 2, project.description, cell_format)

    total_row = len(projects) + 2
    worksheet.write(total_row, 0, 'Всего проектов', total_format)
    worksheet.write(total_row, 1, len(projects), total_format)
    worksheet.write(total_row, 2, '', total_format)

    worksheet.set_column(0, 0, 28)
    worksheet.set_column(1, 1, 18)
    worksheet.set_column(2, 2, 60)

    workbook.close()
    output.seek(0)
    await yandex_client.upload_file(upload_url, output.read())
    return await yandex_client.publish_file(file_path)
