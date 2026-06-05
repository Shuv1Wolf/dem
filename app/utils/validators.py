from decimal import Decimal, InvalidOperation


def parse_required_text(value: str, field_name: str):
    text = str(value or "").strip()

    if not text:
        raise ValueError(f"Поле «{field_name}» обязательно для заполнения.")

    return text


def parse_decimal(value: str, field_name: str, allow_zero: bool = True):
    text = str(value or "").strip().replace(",", ".")

    if not text:
        raise ValueError(f"Поле «{field_name}» обязательно для заполнения.")

    try:
        number = Decimal(text)
    except InvalidOperation:
        raise ValueError(f"Поле «{field_name}» должно быть числом.")

    if number < 0:
        raise ValueError(f"Поле «{field_name}» не может быть отрицательным.")

    if not allow_zero and number == 0:
        raise ValueError(f"Поле «{field_name}» должно быть больше нуля.")

    return number


def parse_int(value: str, field_name: str, allow_zero: bool = True):
    text = str(value or "").strip()

    if not text:
        raise ValueError(f"Поле «{field_name}» обязательно для заполнения.")

    try:
        number = int(text)
    except ValueError:
        raise ValueError(f"Поле «{field_name}» должно быть целым числом.")

    if number < 0:
        raise ValueError(f"Поле «{field_name}» не может быть отрицательным.")

    if not allow_zero and number == 0:
        raise ValueError(f"Поле «{field_name}» должно быть больше нуля.")

    return number


def parse_article_pairs(article_text: str):
    tokens = [
        token.strip()
        for token in str(article_text or "").split(",")
        if token.strip()
    ]

    if len(tokens) < 2 or len(tokens) % 2 != 0:
        raise ValueError("Артикулы задаются парами: артикул, количество.")

    pairs = []

    for index in range(0, len(tokens), 2):
        article = tokens[index]

        try:
            quantity = int(tokens[index + 1])
        except ValueError:
            raise ValueError("Количество товара должно быть целым числом.")

        if quantity <= 0:
            raise ValueError("Количество товара должно быть больше нуля.")

        pairs.append((article, quantity))

    return pairs