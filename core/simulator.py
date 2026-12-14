class CampusBuilding:
    def __init__(self, budget: int = 1000, waste_tons: float = 12.0, energy_kwh: int = 45000, eco_index: float = 62.0):
        self.budget = budget
        self.waste_tons = waste_tons
        self.energy_kwh = energy_kwh
        self.eco_index = eco_index
        self.step = 1
        self.max_steps = 4
        self.history = []


class EcoChallenge:
    def __init__(self, code: str, title: str, cost: int, waste_delta: float, energy_delta: int, eco_delta: float, explanation: str):
        self.code = code
        self.title = title
        self.cost = cost
        self.waste_delta = waste_delta
        self.energy_delta = energy_delta
        self.eco_delta = eco_delta
        self.explanation = explanation


DEFAULT_INITIATIVES = [
    EcoChallenge(
        code="fandomat",
        title="Установка фандоматов в холле корпуса (350 у.е.)",
        cost=350,
        waste_delta=-3.2,
        energy_delta=-500,
        eco_delta=11.0,
        explanation="Сбор алюминиевых банок и ПЭТ-бутылок сократил вывоз несортированных отходов на 3.2 т."
    ),
    EcoChallenge(
        code="led",
        title="Замена освещения аудиторий на светодиодное (300 у.е.)",
        cost=300,
        waste_delta=-0.2,
        energy_delta=-9500,
        eco_delta=9.5,
        explanation="Энергопотребление снизилось на 9 500 кВт·ч; затраты окупятся за 2 учебных семестра."
    ),
    EcoChallenge(
        code="batteries",
        title="Пункт приёма батареек и электроники (150 у.е.)",
        cost=150,
        waste_delta=-0.8,
        energy_delta=0,
        eco_delta=7.0,
        explanation="Предотвращено попадание тяжёлых металлов в почву; вовлечённость студентов выросла."
    ),
    EcoChallenge(
        code="paper_drive",
        title="Студенческая акция по сбору макулатуры (100 у.е.)",
        cost=100,
        waste_delta=-2.1,
        energy_delta=-1200,
        eco_delta=6.5,
        explanation="Собрано 2.1 тонны бумажных отходов, что снизило расходы на вывоз ТКО."
    ),
]


class EcoSimulator:
    def __init__(self):
        self.campus = CampusBuilding()
        self.initiatives = DEFAULT_INITIATIVES
        self.last_report = "Выберите управленческую инициативу для снижения экологического следа кампуса."

    def apply_initiative(self, code: str) -> bool:
        if self.campus.step > self.campus.max_steps:
            self.last_report = "Симуляция завершена. Нажмите «Сохранить результат»."
            return False

        chosen = next((i for i in self.initiatives if i.code == code), None)
        if not chosen:
            return False

        if self.campus.budget < chosen.cost:
            self.last_report = f"Недостаточно бюджета ({self.campus.budget} у.е.) для реализации меры стоимостью {chosen.cost} у.е."
            return False

        self.campus.budget -= chosen.cost
        self.campus.waste_tons = max(0.5, round(self.campus.waste_tons + chosen.waste_delta, 1))
        self.campus.energy_kwh = max(10000, self.campus.energy_kwh + chosen.energy_delta)
        self.campus.eco_index = min(100.0, round(self.campus.eco_index + chosen.eco_delta, 1))
        self.campus.step += 1
        self.campus.history.append(chosen.title)
        self.last_report = f"Шаг выполнен: {chosen.explanation}"
        return True

# Сбалансирована стоимость и эффект от установки фандоматов

# Уточнён коэффициент снижения энергопотребления

# Добавлено уведомление при нехватке средств на инициативу
