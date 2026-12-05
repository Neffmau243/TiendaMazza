"""Validacion de cantidades e importes antes de escribir en MySQL."""

from decimal import Decimal, InvalidOperation, ROUND_HALF_UP


def integer(value, field, minimum=1):
    try:
        number = Decimal(str(value))
        if not number.is_finite() or number != number.to_integral_value() or not minimum <= number <= 2147483647:
            raise ValueError()
        return int(number)
    except (InvalidOperation, ValueError, TypeError):
        raise ValueError(f'{field}: se esperaba un entero mayor o igual a {minimum}')


def money(value, field='Importe'):
    try:
        number = Decimal(str(value))
        if not number.is_finite() or not 0 <= number <= Decimal('99999999.99'):
            raise ValueError()
        return number.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    except (InvalidOperation, ValueError, TypeError):
        raise ValueError(f'{field}: se esperaba un importe valido no negativo')


def validate_items(items):
    if not isinstance(items, list) or not items or not all(isinstance(item, dict) for item in items):
        raise ValueError('Agrega al menos un producto valido')


def date_range(start, end):
    from datetime import date
    for value in (start, end):
        if value:
            try:
                date.fromisoformat(value)
            except (ValueError, TypeError):
                raise ValueError('Fecha invalida; utiliza AAAA-MM-DD')
    if start and end and start > end:
        raise ValueError('La fecha inicial no puede ser posterior a la final')
