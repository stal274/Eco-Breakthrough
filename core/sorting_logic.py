import random


class WasteItem:
    def __init__(self, item_id: int, name: str, marking: str, container_code: str, fact_text: str):
        self.id = item_id
        self.name = name
        self.marking = marking
        self.container_code = container_code
        self.fact_text = fact_text


class SortingGameSession:
    def __init__(self, waste_pool: list[dict], initial_eco_index: float = 70.0):
        self.pool = [
            WasteItem(w["id"], w["name"], w["marking"], w["container_code"], w["fact_text"])
            for w in waste_pool
        ]
        self.score = 0
        self.eco_index = initial_eco_index
        self.correct_count = 0
        self.mistake_count = 0
        self.current_item = self.next_item()
        self.last_feedback = "Перетащите объект мышью в соответствующий контейнер."
        self.last_status = "info"

    def next_item(self) -> WasteItem:
        if not self.pool:
            return WasteItem(0, "Пластиковая бутылка", "PET 01", "plastic", "Пластик подлежит переработке.")
        return random.choice(self.pool)

    def evaluate_drop(self, target_container_code: str) -> bool:
        if self.current_item.container_code == target_container_code:
            self.score += 10
            self.correct_count += 1
            self.eco_index = min(100.0, self.eco_index + 2.5)
            self.last_feedback = f"[OK] Верно (+10 баллов)! {self.current_item.fact_text}"
            self.last_status = "ok"
            self.current_item = self.next_item()
            return True
        else:
            self.score = max(0, self.score - 5)
            self.mistake_count += 1
            self.eco_index = max(0.0, self.eco_index - 3.0)
            self.last_feedback = (
                f"[Ошибка] -5 баллов. Объект «{self.current_item.name}» ({self.current_item.marking}) "
                f"не относится к этому контейнеру."
            )
            self.last_status = "err"
            self.current_item = self.next_item()
            return False

# Оптимизирована выборка карточек из пула заданий

# Уточнена формула изменения индекса экологичности

# Границы индекса экологичности зафиксированы в [0.0, 100.0]
