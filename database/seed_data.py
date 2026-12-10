from database.db_manager import init_db, SessionLocal, hash_password
from database.models import (
    Role, User, Statistic, Setting, Level, Container,
    WasteType, Task, GameSession, Achievement, UserAchievement, EduMaterial
)


def seed():
    init_db()
    db = SessionLocal()

    if db.query(Role).count() > 0:
        db.close()
        return

    # 1. Роли (таблица 1 отчёта)
    r_admin = Role(name="admin", permissions="all")
    r_manager = Role(name="manager", permissions="content,stats,play")
    r_student = Role(name="student", permissions="play,profile")
    db.add_all([r_admin, r_manager, r_student])
    db.flush()

    # 2. Пользователи (таблица 1 отчёта)
    users_seed = [
        (r_admin.id, "admin", "Администратор системы", "EcoAdmin#2025", 320, 88.0),
        (r_manager.id, "manager", "Сотрудник НОЦУР МУИВ", "EcoManager#2025", 210, 81.5),
        (r_student.id, "student", "Плющай П. А.", "EcoUser#2025", 155, 78.0),
    ]
    created_users = {}
    for role_id, login, full_name, pwd, score, rating in users_seed:
        u = User(
            role_id=role_id,
            login=login,
            full_name=full_name,
            pass_hash=hash_password(pwd),
            is_active=True,
        )
        db.add(u)
        db.flush()
        db.add(Statistic(user_id=u.id, total_score=score, eco_rating=rating))
        db.add(Setting(user_id=u.id, sound_on=True, fullscreen=False))
        created_users[login] = u

    # 3. Уровень
    lvl1 = Level(title="Уровень 1: Раздельный сбор отходов (Кампус МУИВ)", difficulty=1, time_sec=120)
    db.add(lvl1)
    db.flush()

    # История сессий для студента (для графика в личном кабинете)
    for sc in [65, 85, 80, 115, 130, 155]:
        db.add(GameSession(user_id=created_users["student"].id, level_id=lvl1.id, score=sc))

    # 4. Контейнеры
    c_plastic = Container(code="plastic", label="ПЛАСТИК", subtitle="Маркировка 01, 02, 04", color_hex="#F57C00")
    c_paper = Container(code="paper", label="БУМАГА", subtitle="Картон, тетради, бумага", color_hex="#1976D2")
    c_glass = Container(code="glass", label="СТЕКЛО", subtitle="Бутылки, стеклянные банки", color_hex="#388E3C")
    c_organic = Container(code="organic", label="ОРГАНИКА", subtitle="Пищевые остатки", color_hex="#5D4037")
    db.add_all([c_plastic, c_paper, c_glass, c_organic])
    db.flush()

    # 5. Карточки отходов
    wastes = [
        (c_plastic.id, "Пластиковая бутылка (0.5 л)", "PET 01", "Переработка ПЭТ-бутылок экономит до 60 % энергии по сравнению с первичным производством."),
        (c_plastic.id, "Флакон от бытовой химии", "HDPE 02", "Пластик высокой плотности (02) перерабатывается в трубы, канистры и уличную мебель."),
        (c_paper.id, "Картонная коробка", "PAP 20", "Переработка 1 тонны макулатуры спасает около 17 деревьев и экономит 20 000 литров воды."),
        (c_paper.id, "Исписанная тетрадь", "PAP 22", "Перед сдачей тетради в макулатуру необходимо удалить металлические скрепки и пластиковую обложку."),
        (c_glass.id, "Стеклянная бутылка", "GL 70", "Стекло можно перерабатывать бесконечное число раз без потери качества материала."),
        (c_glass.id, "Стеклянная банка", "GL 71", "Перед сдачей стеклянную тару рекомендуется ополоснуть от остатков пищи."),
        (c_organic.id, "Кожура банана и огрызок", "ORG", "Органические отходы при компостировании превращаются в безопасное удобрение для озеленения кампуса."),
        (c_organic.id, "Кофейная гуща", "ORG", "Кофейный жмых богат азотом и используется для улучшения почвенных смесей."),
    ]
    for cid, name, mark, fact in wastes:
        w = WasteType(container_id=cid, name=name, marking=mark, fact_text=fact, decay_years=100)
        db.add(w)
        db.flush()
        db.add(Task(level_id=lvl1.id, waste_id=w.id, reward_pts=10))

    # 6. Достижения
    ach1 = Achievement(title="Сортировщик I уровня", condition="Набрать 50 баллов в игре", min_score=50)
    ach2 = Achievement(title="Зелёный кампус", condition="Набрать 120 баллов и повысить индекс экологичности", min_score=120)
    ach3 = Achievement(title="Эко-лидер вуза", condition="Набрать 500 суммарных баллов", min_score=500)
    db.add_all([ach1, ach2, ach3])
    db.flush()

    db.add(UserAchievement(user_id=created_users["student"].id, ach_id=ach1.id))
    db.add(UserAchievement(user_id=created_users["student"].id, ach_id=ach2.id))

    # 7. Образовательные материалы
    db.add(EduMaterial(
        level_id=lvl1.id,
        title="Проект «Зелёный кампус» МУИВ",
        fact_text="В Московском университете им. С.Ю. Витте внедряется раздельный сбор отходов и энергосберегающие технологии."
    ))

    db.commit()
    db.close()
    print("База данных успешно инициализирована!")


if __name__ == "__main__":
    seed()

# Актуализированы справочные материалы для уровня 1

# Добавлена история прохождения для демонстрации графика
