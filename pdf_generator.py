
from io import BytesIO
from datetime import date
from xml.sax.saxutils import escape
import re

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    HRFlowable
)


def generate_pdf_report(query, summary, articles):

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=0.7 * inch,
        leftMargin=0.7 * inch,
        topMargin=0.7 * inch,
        bottomMargin=0.7 * inch
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        textColor=colors.darkblue,
        spaceAfter=15
    )

    heading_style = ParagraphStyle(
        "ReportHeading",
        parent=styles["Heading2"],
        textColor=colors.darkblue,
        spaceBefore=12,
        spaceAfter=6
    )

    body_style = ParagraphStyle(
        "ReportBody",
        parent=styles["BodyText"],
        leading=15,
        spaceAfter=7
    )

    story = []

    # Report title
    story.append(
        Paragraph("AI Equity Research News Report", title_style)
    )

    story.append(
        Paragraph(f"<b>Research Query:</b> {escape(query)}", body_style)
    )

    story.append(
        Paragraph(
            f"<b>Report Date:</b> {date.today().strftime('%d %B %Y')}",
            body_style
        )
    )

    story.append(Spacer(1, 12))
    story.append(HRFlowable(width="100%", color=colors.grey))
    story.append(Spacer(1, 12))

    # AI-generated summary
    story.append(
        Paragraph("AI-Generated Research Summary", heading_style)
    )

    for line in summary.split("\n"):

        line = line.strip()

        if not line:
            story.append(Spacer(1, 5))
            continue

        if line.startswith("#"):
            heading = line.lstrip("#").strip()
            story.append(
                Paragraph(escape(heading), heading_style)
            )

        else:
            line = escape(line)
            line = re.sub(
                r"\*\*(.*?)\*\*",
                r"<b>\1</b>",
                line
            )

            if line.startswith("- ") or line.startswith("* "):
                line = "&#8226; " + line[2:]

            story.append(
                Paragraph(line, body_style)
            )

    # Article sources
    story.append(Spacer(1, 15))
    story.append(
        Paragraph("News Article Sources", heading_style)
    )

    for index, article in enumerate(articles, start=1):

        title = escape(
            article.get("title") or "Title unavailable"
        )

        source = escape(
            (article.get("source") or {}).get("name")
            or "Unknown source"
        )

        published = escape(
            article.get("publishedAt") or "Date unavailable"
        )

        story.append(
            Paragraph(
                f"<b>{index}. {title}</b><br/>"
                f"Source: {source}<br/>"
                f"Published: {published}",
                body_style
            )
        )

    document.build(story)

    pdf_bytes = buffer.getvalue()
    buffer.close()

    return pdf_bytes
