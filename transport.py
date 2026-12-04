"""Транспортная задача: распределение нагрузки между залами.

Поставщики  - виды занятий (сколько занятий в неделю надо провести).
Потребители - залы (сколько занятий в неделю зал может принять).
Стоимость   - во сколько рублей обходится одно занятие этого вида в этом зале.
Нужно распределить занятия по залам так, чтобы затраты были минимальны.
"""
from scipy.optimize import linprog

# Данные для примера
CLASS_TYPES = ["Йога", "Силовая", "Кардио"]
HALLS = ["Малый зал", "Большой зал", "Кардио-зал"]
SUPPLY = [10, 15, 12]           # занятий в неделю по видам
DEMAND = [12, 15, 10]           # слотов в неделю по залам
COST = [[4, 6, 8],              # Йога по залам
        [7, 5, 9],              # Силовая по залам
        [8, 7, 3]]              # Кардио по залам


def northwest_corner(supply, demand):
    """Начальный план методом северо-западного угла."""
    supply = supply[:]   # копии, чтобы не портить исходные списки
    demand = demand[:]
    plan = [[0] * len(demand) for _ in supply]
    i = 0
    j = 0
    while i < len(supply) and j < len(demand):
        x = min(supply[i], demand[j])  # сколько можно поставить в клетку
        plan[i][j] = x
        supply[i] -= x
        demand[j] -= x
        if supply[i] == 0:   # поставщик исчерпан - переходим к следующему
            i += 1
        else:                # потребитель насыщен - переходим к следующему
            j += 1
    return plan


def plan_cost(plan, cost):
    """Общая стоимость плана."""
    total = 0
    for i in range(len(plan)):
        for j in range(len(plan[i])):
            total += plan[i][j] * cost[i][j]
    return total


def solve_transport(supply, demand, cost):
    """Оптимальный план (линейное программирование, scipy)."""
    if sum(supply) != sum(demand):
        raise ValueError("Задача не сбалансирована: сумма предложения не равна спросу")
    m = len(supply)
    n = len(demand)

    # Переменная x[i][j] лежит в списке под номером i*n + j
    c = [cost[i][j] for i in range(m) for j in range(n)]

    a_eq = []  # левые части уравнений
    b_eq = []  # правые части
    for i in range(m):               # сумма по строке i = supply[i]
        row = [0] * (m * n)
        for j in range(n):
            row[i * n + j] = 1
        a_eq.append(row)
        b_eq.append(supply[i])
    for j in range(n):               # сумма по столбцу j = demand[j]
        row = [0] * (m * n)
        for i in range(m):
            row[i * n + j] = 1
        a_eq.append(row)
        b_eq.append(demand[j])

    result = linprog(c, A_eq=a_eq, b_eq=b_eq, bounds=(0, None), method="highs")
    return [[round(result.x[i * n + j]) for j in range(n)] for i in range(m)]


def print_plan(plan, title):
    print(title)
    print("{:<10}".format("") + "".join("{:>13}".format(h) for h in HALLS))
    for i, row in enumerate(plan):
        print("{:<10}".format(CLASS_TYPES[i]) + "".join("{:>13}".format(x) for x in row))


def run_demo():
    """Решаем пример и сравниваем начальный и оптимальный планы."""
    start = northwest_corner(SUPPLY, DEMAND)
    best = solve_transport(SUPPLY, DEMAND, COST)
    print_plan(start, "Начальный план (северо-западный угол):")
    print("Стоимость:", plan_cost(start, COST), "руб.\n")
    print_plan(best, "Оптимальный план:")
    print("Стоимость:", plan_cost(best, COST), "руб.")


if __name__ == "__main__":
    run_demo()
