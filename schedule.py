"""Модуль 2: Расписание групповых занятий."""
from exceptions import ClassNotFoundError, HallNotFoundError


class Hall:
    """Зал клуба."""

    def __init__(self, hall_id, name, capacity):
        self.hall_id = hall_id
        self.name = name
        self.capacity = capacity  # сколько человек помещается


class GroupClass:
    """Групповое занятие."""

    def __init__(self, class_id, title, hall, start):
        self.class_id = class_id
        self.title = title
        self.hall = hall
        self.start = start               # дата и время начала (datetime)
        self.capacity = hall.capacity    # вместимость группы = вместимость зала


class Schedule:
    """Расписание: залы и занятия."""

    def __init__(self):
        self.halls = {}
        self.classes = {}
        self.next_hall_id = 1
        self.next_class_id = 1

    def add_hall(self, name, capacity):
        hall = Hall(self.next_hall_id, name, capacity)
        self.halls[hall.hall_id] = hall
        self.next_hall_id += 1
        return hall

    def add_class(self, title, hall_id, start):
        if hall_id not in self.halls:
            raise HallNotFoundError(f"Зал №{hall_id} не найден")
        gym_class = GroupClass(self.next_class_id, title, self.halls[hall_id], start)
        self.classes[gym_class.class_id] = gym_class
        self.next_class_id += 1
        return gym_class

    def get_class(self, class_id):
        if class_id not in self.classes:
            raise ClassNotFoundError(f"Занятие №{class_id} не найдено")
        return self.classes[class_id]
