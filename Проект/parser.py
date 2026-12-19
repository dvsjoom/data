import re

import pymupdf


def extract_text(file_path):
    document = pymupdf.open(file_path)

    text = ""

    for page in document:
        text += page.get_text() + "\n"

    document.close()

    return text


def extract_sber_balance(text, keyword):
    lines = text.splitlines()

    for i, line in enumerate(lines):
        if line.strip() == keyword.strip():
            values = []

            for next_line in lines[i + 1:i + 8]:
                value = next_line.strip()

                if not value:
                    continue

                value = value.replace(" ", "").replace(",", ".")

                try:
                    values.append(float(value))
                except ValueError:
                    if values:
                        break

                if len(values) == 2:
                    return values

    return None


def extract_sber_profit(text):
    keyword = "Прибыль за год"

    index = text.find(
        keyword,
        text.find("Обобщенный консолидированный отчет о прибылях и убытках")
        + 100
    )

    if index == -1:
        return None

    lines = text[index:].splitlines()

    values = []

    for line in lines[1:]:
        value = line.strip().replace(" ", "").replace(",", ".")

        try:
            values.append(float(value))
        except ValueError:
            if values:
                break

        if len(values) == 2:
            return values

    return None


def extract_row_values(text, keyword):
    lines = text.splitlines()

    for i, line in enumerate(lines):
        if line.strip() == keyword:
            numbers = []

            for next_line in lines[i + 1:i + 8]:
                value = next_line.strip()

                if not value:
                    continue

                if re.fullmatch(r"\(?-?\d[\d ]*\)?", value):
                    number = value.replace(" ", "")

                    if number.startswith("(") and number.endswith(")"):
                        number = "-" + number[1:-1]

                    number = int(number)

                    if abs(number) < 1000:
                        continue

                    numbers.append(number)

                    if len(numbers) == 2:
                        return numbers

                elif numbers:
                    break

    return None



