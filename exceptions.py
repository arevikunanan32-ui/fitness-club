"""Собственные исключения проекта (классы-исключения).

Все они наследуются от FitnessError, поэтому в main.py
можно поймать любую нашу ошибку одной строкой: except FitnessError.
"""


class FitnessError(Exception):
    """Базовая ошибка фитнес-клуба."""


class ClientNotFoundError(FitnessError):
    """Клиента с таким номером нет."""


class HallNotFoundError(FitnessError):
    """Зала с таким номером нет."""


class ClassNotFoundError(FitnessError):
    """Занятия с таким номером нет в расписании."""


class BookingNotFoundError(FitnessError):
    """Записи с таким номером нет."""


class UnknownSubscriptionError(FitnessError):
    """Такого вида абонемента не существует."""


class ClassFullError(FitnessError):
    """В группе нет свободных мест (контроль вместимости)."""


class AlreadyBookedError(FitnessError):
    """Клиент уже записан на это занятие."""


class NoSubscriptionError(FitnessError):
    """У клиента нет действующего абонемента."""
