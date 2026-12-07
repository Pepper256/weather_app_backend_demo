from __future__ import annotations

import csv
import io
import json
from dataclasses import dataclass
from datetime import UTC, date, datetime, timezone
from xml.etree import ElementTree as ET

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from reportlab.platypus import (
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from app.core.logging import get_logger
from app.repo.interfaces.unit_of_work import UnitOfWork
from app.schema import DailyWeatherOutput, ExportFormat
from app.services.base import BaseService
from app.services.errors import ValidationError

PDF_FONT = "STSong-Light"
logger = get_logger(__name__)


@dataclass(frozen=True)
class ExportResult:
    """Serialized export ready for the API layer to stream."""

    content: bytes
    media_type: str
    filename: str


class ExportService(BaseService):
    """Serialize stored weather data into an export format."""

    def __init__(self, uow: UnitOfWork) -> None:
        super().__init__(uow)
        self.daily_weathers = uow.daily_weathers

    def export_daily_weather(
        self,
        export_format: ExportFormat,
        *,
        location_id: int | None = None,
        start_date: date | None = None,
        end_date: date | None = None,
    ) -> ExportResult:
        """Build JSON, CSV, XML, Markdown, or PDF bytes."""
        days = self._load_days(
            location_id=location_id,
            start_date=start_date,
            end_date=end_date,
        )

        if export_format is ExportFormat.json:
            content = self._to_json(days)
            media_type = "application/json"
        elif export_format is ExportFormat.csv:
            content = self._to_csv(days)
            media_type = "text/csv; charset=utf-8"
        elif export_format is ExportFormat.xml:
            content = self._to_xml(days)
            media_type = "application/xml; charset=utf-8"
        elif export_format is ExportFormat.markdown:
            content = self._to_markdown(days)
            media_type = "text/markdown; charset=utf-8"
        elif export_format is ExportFormat.pdf:
            content = self._to_pdf(days)
            media_type = "application/pdf"
        else:
            logger.error(
                "[error] function: export_daily_weather, time: %s",
                datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            )
            raise ValidationError(f"Unsupported export format: {export_format}")

        timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        extension = (
            "md" if export_format is ExportFormat.markdown else export_format.value
        )
        return ExportResult(
            content=content,
            media_type=media_type,
            filename=f"weather_export_{timestamp}.{extension}",
        )

    def _load_days(
        self,
        *,
        location_id: int | None,
        start_date: date | None,
        end_date: date | None,
    ) -> list[DailyWeatherOutput]:
        rows = self.daily_weathers.search(
            location_id=location_id,
            start_date=start_date,
            end_date=end_date,
            limit=None,
            with_events=True,
        )
        return [DailyWeatherOutput.model_validate(row) for row in rows]

    @staticmethod
    def _to_json(days: list[DailyWeatherOutput]) -> bytes:
        payload = [day.model_dump(mode="json") for day in days]
        return json.dumps(
            payload,
            ensure_ascii=False,
            indent=2,
        ).encode("utf-8")

    @staticmethod
    def _to_csv(days: list[DailyWeatherOutput]) -> bytes:
        buffer = io.StringIO(newline="")
        fieldnames = [
            "daily_weather_id",
            "location_id",
            "date",
            "highest_temperature",
            "lowest_temperature",
            "weather_id",
            "name",
            "temperature",
            "date_time",
        ]
        writer = csv.DictWriter(
            buffer,
            fieldnames=fieldnames,
            lineterminator="\n",
        )
        writer.writeheader()

        for day in days:
            hourly = day.hourly or [None]
            for hour in hourly:
                writer.writerow(
                    {
                        "daily_weather_id": day.daily_weather_id,
                        "location_id": day.location_id,
                        "date": day.date.isoformat(),
                        "highest_temperature": day.highest_temperature,
                        "lowest_temperature": day.lowest_temperature,
                        "weather_id": hour.weather_id if hour else "",
                        "name": hour.name if hour else "",
                        "temperature": hour.temperature if hour else "",
                        "date_time": (
                            hour.date_time.isoformat() if hour else ""
                        ),
                    }
                )

        return buffer.getvalue().encode("utf-8")

    @staticmethod
    def _to_xml(days: list[DailyWeatherOutput]) -> bytes:
        root = ET.Element("weather_export")
        root.set("generated_at", datetime.now(timezone.utc).isoformat())

        for day in days:
            day_el = ET.SubElement(
                root,
                "daily_weather",
                {
                    "id": str(day.daily_weather_id),
                    "location_id": str(day.location_id),
                    "date": day.date.isoformat(),
                    "highest_temperature": str(day.highest_temperature),
                    "lowest_temperature": str(day.lowest_temperature),
                },
            )
            hourly_el = ET.SubElement(day_el, "hourly")
            for hour in day.hourly:
                ET.SubElement(
                    hourly_el,
                    "weather",
                    {
                        "id": str(hour.weather_id),
                        "name": hour.name,
                        "temperature": str(hour.temperature),
                        "date_time": hour.date_time.isoformat(),
                    },
                )

        ET.indent(root, space="  ")
        return ET.tostring(root, encoding="utf-8", xml_declaration=True)

    @staticmethod
    def _to_markdown(days: list[DailyWeatherOutput]) -> bytes:
        lines = [
            "# Weather Export",
            "",
            f"Generated at: {datetime.now(timezone.utc).isoformat()}",
            "",
            "| Daily ID | Location ID | Date | High (°C) | Low (°C) |",
            "|---:|---:|---|---:|---:|",
        ]

        if not days:
            lines.append("| - | - | No weather data | - | - |")
            return ("\n".join(lines) + "\n").encode("utf-8")

        for day in days:
            lines.append(
                f"| {day.daily_weather_id} | {day.location_id} | "
                f"{day.date.isoformat()} | {day.highest_temperature} | "
                f"{day.lowest_temperature} |"
            )

        for day in days:
            lines.extend(
                [
                    "",
                    f"## {day.date.isoformat()}",
                    "",
                    "| Time (UTC) | Weather | Temperature (°C) |",
                    "|---|---|---:|",
                ]
            )
            if not day.hourly:
                lines.append("| - | No hourly data | - |")
                continue
            for hour in day.hourly:
                lines.append(
                    f"| {hour.date_time.isoformat()} | "
                    f"{hour.name} | {hour.temperature} |"
                )

        return ("\n".join(lines) + "\n").encode("utf-8")

    @staticmethod
    def _to_pdf(days: list[DailyWeatherOutput]) -> bytes:
        _ensure_pdf_font()
        buffer = io.BytesIO()
        document = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            leftMargin=12 * mm,
            rightMargin=12 * mm,
            topMargin=14 * mm,
            bottomMargin=14 * mm,
            title="Weather Export",
        )
        styles = getSampleStyleSheet()
        for style_name in ("Title", "Heading2", "Normal"):
            styles[style_name].fontName = PDF_FONT

        story = [
            Paragraph("Weather Export", styles["Title"]),
            Paragraph(
                "Generated at: "
                + datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
                styles["Normal"],
            ),
            Spacer(1, 8),
        ]

        if not days:
            story.append(Paragraph("No weather data.", styles["Normal"]))
            document.build(story)
            return buffer.getvalue()

        for day in days:
            story.append(
                Paragraph(
                    f"{day.date.isoformat()} · Location {day.location_id}",
                    styles["Heading2"],
                )
            )
            story.append(
                Paragraph(
                    f"Daily ID {day.daily_weather_id} · "
                    f"High {day.highest_temperature} °C · "
                    f"Low {day.lowest_temperature} °C",
                    styles["Normal"],
                )
            )
            story.append(Spacer(1, 4))

            if not day.hourly:
                story.append(
                    Paragraph("No hourly weather records.", styles["Normal"])
                )
                story.append(Spacer(1, 8))
                continue

            data = [["Time (UTC)", "Weather", "Temp (°C)"]]
            for hour in day.hourly:
                data.append(
                    [
                        hour.date_time.strftime("%Y-%m-%d %H:%M"),
                        hour.name,
                        str(hour.temperature),
                    ]
                )

            table = Table(
                data,
                colWidths=[45 * mm, 80 * mm, 30 * mm],
                repeatRows=1,
            )
            table.setStyle(
                TableStyle(
                    [
                        ("FONTNAME", (0, 0), (-1, -1), PDF_FONT),
                        ("FONTSIZE", (0, 0), (-1, -1), 8),
                        ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
                        ("GRID", (0, 0), (-1, -1), 0.25, colors.grey),
                        ("VALIGN", (0, 0), (-1, -1), "TOP"),
                        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.whitesmoke]),
                    ]
                )
            )
            story.extend([table, Spacer(1, 10)])

        document.build(story)
        return buffer.getvalue()


def _ensure_pdf_font() -> None:
    try:
        pdfmetrics.getFont(PDF_FONT)
    except KeyError:
        pdfmetrics.registerFont(UnicodeCIDFont(PDF_FONT))
