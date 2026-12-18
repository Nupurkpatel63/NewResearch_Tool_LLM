
from io import BytesIO
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter


def generate_excel_report(articles):

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Research News"

    # Excel column headings
    headers = [
        "Article Title",
        "News Source",
        "Published Date",
        "Description",
        "Article URL"
    ]

    sheet.append(headers)

    # Header formatting
    for cell in sheet[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill(
            start_color="1F4E78",
            end_color="1F4E78",
            fill_type="solid"
        )
        cell.alignment = Alignment(
            horizontal="center",
            vertical="center"
        )

    # Add article information
    for article in articles:

        title = article.get("title") or "Title unavailable"

        source = (
            (article.get("source") or {}).get("name")
            or "Unknown source"
        )

        published = article.get("publishedAt") or "Date unavailable"

        description = (
            article.get("description")
            or "Description unavailable"
        )

        url = article.get("url") or ""

        sheet.append([
            title,
            source,
            published,
            description,
            url
        ])

    # Adjust column widths
    column_widths = {
        "A": 55,
        "B": 25,
        "C": 25,
        "D": 70,
        "E": 55
    }

    for column, width in column_widths.items():
        sheet.column_dimensions[column].width = width

    # Wrap text
    for row in sheet.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(
                vertical="top",
                wrap_text=True
            )

    # Freeze header row
    sheet.freeze_panes = "A2"

    # Add filter
    sheet.auto_filter.ref = sheet.dimensions

    # Save workbook to memory
    buffer = BytesIO()
    workbook.save(buffer)

    return buffer.getvalue()
