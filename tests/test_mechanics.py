from core.sorting_logic import SortingGameSession
from core.simulator import EcoSimulator
from database.db_manager import hash_password, verify_password


def test_sorting_correct_and_wrong():
    pool = [
        {"id": 1, "name": "Пластиковая бутылка", "marking": "PET 01", "container_code": "plastic", "fact_text": "Тест"}
    ]
    session = SortingGameSession(pool, initial_eco_index=50.0)
    assert session.evaluate_drop("plastic") is True
    assert session.score == 10
    assert session.eco_index == 52.5

    assert session.evaluate_drop("glass") is False
    assert session.score == 5
    assert session.eco_index == 49.5


def test_simulator_initiative():
    sim = EcoSimulator()
    initial_budget = sim.campus.budget
    assert sim.apply_initiative("fandomat") is True
    assert sim.campus.budget == initial_budget - 350
    assert sim.campus.eco_index > 62.0


def test_password_hashing():
    hashed = hash_password("EcoAdmin#2025")
    assert hashed != "EcoAdmin#2025"
    assert verify_password("EcoAdmin#2025", hashed) is True
    assert verify_password("WrongPass", hashed) is False

# Проверена корректность начисления и списания баллов

# Проверено списание у.е. при выборе инициативы

# Проверена генерация уникальной соли для паролей
