import re
from html import unescape

from django.core.exceptions import ValidationError


SEAT_PATTERN = re.compile(
    r"^[A-Za-zА-Яа-яЁё]*[0-9]+$"
)


def parse_group_text(text):
    participants = []
    scramblers = []

    section = None
    used_seats = set()

    for line_number, raw_line in enumerate(
        text.splitlines(),
        start=1
    ):
        line = unescape(raw_line)
        line = " ".join(line.split())

        if not line:
            continue

        heading = (
            line.lstrip("#")
            .strip()
            .rstrip(":")
            .casefold()
        )

        # Определяем начало списка участников
        if heading == "участники":
            section = "participants"
            continue

        # Определяем начало списка скрамблёров
        if heading in ("скрамблёры", "скрамблеры"):
            section = "scramblers"
            continue

        # Обрабатываем участников
        if section == "participants":

            parts = line.rsplit(maxsplit=1)

            if len(parts) != 2:
                raise ValidationError(
                    f"Строка {line_number}: "
                    f"не указано имя или место — {line}"
                )

            name, seat = parts

            seat = seat.upper()

            if not SEAT_PATTERN.fullmatch(seat):
                raise ValidationError(
                    f"Строка {line_number}: "
                    f"некорректное место — {seat}"
                )

            if seat in used_seats:
                raise ValidationError(
                    f"Место {seat} указано несколько раз."
                )

            used_seats.add(seat)

            participants.append({
                "name": name,
                "seat": seat
            })

        # Обрабатываем скрамблёров
        elif section == "scramblers":

            scramblers.append({
                "name": line
            })

        else:
            raise ValidationError(
                f"Строка {line_number}: "
                "сначала укажите заголовок раздела."
            )

    if not participants:
        raise ValidationError(
            "Список участников пуст."
        )

    return {
        "participants": participants,
        "scramblers": scramblers
    }