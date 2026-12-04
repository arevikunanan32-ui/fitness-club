"""Модуль 5: Отчётность. Каждая функция возвращает готовый текст отчёта."""


def attendance_report(schedule, booking_service):
    """Посещаемость: по каждому занятию сколько записано и сколько пришло."""
    lines = ["ОТЧЁТ «ПОСЕЩАЕМОСТЬ»"]
    for c in schedule.classes.values():
        booked = booking_service.count_for_class(c.class_id)
        came = sum(1 for b in booking_service.bookings
                   if b.class_id == c.class_id and b.attended)
        lines.append(f"{c.start:%d.%m.%Y %H:%M} | {c.title} ({c.hall.name}): "
                     f"записано {booked}, пришло {came}")
    return "\n".join(lines)


def hall_load_report(schedule, booking_service):
    """Загрузка залов: какой процент мест занят."""
    lines = ["ОТЧЁТ «ЗАГРУЗКА ЗАЛОВ»"]
    for hall in schedule.halls.values():
        places = 0  # всего мест на всех занятиях зала
        taken = 0   # из них занято
        for c in schedule.classes.values():
            if c.hall.hall_id == hall.hall_id:
                places += c.capacity
                taken += booking_service.count_for_class(c.class_id)
        percent = taken / places * 100 if places > 0 else 0
        lines.append(f"{hall.name}: занято {taken} из {places} мест ({percent:.0f}%)")
    return "\n".join(lines)


def revenue_report(payment_service):
    """Выручка по видам абонементов."""
    lines = ["ОТЧЁТ «ВЫРУЧКА ПО АБОНЕМЕНТАМ»"]
    by_kind = {}
    for p in payment_service.payments:
        by_kind[p.kind] = by_kind.get(p.kind, 0) + p.amount
    for kind, total in by_kind.items():
        lines.append(f"{kind}: {total} руб.")
    lines.append(f"ИТОГО: {sum(by_kind.values())} руб.")
    return "\n".join(lines)
