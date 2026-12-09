import bcrypt
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from config import DATABASE_URL
from database.models import (
    Base, Role, User, Statistic, Setting, Level, Container,
    WasteType, Task, GameSession, Achievement, UserAchievement, EduMaterial
)

engine = create_engine(DATABASE_URL, echo=False, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def init_db():
    Base.metadata.create_all(bind=engine)


def hash_password(plain_password: str) -> str:
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(plain_password.encode("utf-8"), salt).decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))


class DBManager:
    def __init__(self):
        self.db = SessionLocal()

    def close(self):
        self.db.close()

    def authenticate(self, login: str, password: str):
        user = self.db.query(User).filter(User.login == login.strip()).first()
        if not user or not user.is_active:
            return None
        if verify_password(password, user.pass_hash):
            return {
                "id": user.id,
                "login": user.login,
                "full_name": user.full_name,
                "role": user.role.name,
            }
        return None

    def get_waste_items(self):
        items = self.db.query(WasteType).all()
        result = []
        for w in items:
            result.append({
                "id": w.id,
                "name": w.name,
                "marking": w.marking,
                "fact_text": w.fact_text,
                "container_code": w.container.code,
                "container_label": w.container.label,
            })
        return result

    def get_containers(self):
        containers = self.db.query(Container).all()
        return [
            {
                "code": c.code,
                "label": c.label,
                "subtitle": c.subtitle,
                "color_hex": c.color_hex,
            }
            for c in containers
        ]

    def save_session_result(self, user_id: int, score: int, eco_index: float, level_id: int = 1):
        session_rec = GameSession(user_id=user_id, level_id=level_id, score=score)
        self.db.add(session_rec)

        stat = self.db.query(Statistic).filter(Statistic.user_id == user_id).first()
        if stat:
            stat.total_score += max(0, score)
            stat.eco_rating = round(eco_index, 1)

        # Проверка достижений
        if stat:
            achievements = self.db.query(Achievement).all()
            unlocked_ids = {
                ua.ach_id for ua in self.db.query(UserAchievement).filter(UserAchievement.user_id == user_id).all()
            }
            for ach in achievements:
                if ach.id not in unlocked_ids and stat.total_score >= ach.min_score:
                    self.db.add(UserAchievement(user_id=user_id, ach_id=ach.id))

        self.db.commit()

    def get_user_dashboard(self, user_id: int):
        stat = self.db.query(Statistic).filter(Statistic.user_id == user_id).first()
        sessions = (
            self.db.query(GameSession)
            .filter(GameSession.user_id == user_id)
            .order_by(GameSession.id.asc())
            .all()
        )
        all_ach = self.db.query(Achievement).all()
        unlocked_ids = {
            ua.ach_id for ua in self.db.query(UserAchievement).filter(UserAchievement.user_id == user_id).all()
        }
        ach_list = [
            {
                "title": a.title,
                "condition": a.condition,
                "unlocked": a.id in unlocked_ids,
            }
            for a in all_ach
        ]
        return {
            "total_score": stat.total_score if stat else 0,
            "eco_rating": stat.eco_rating if stat else 50.0,
            "scores_history": [s.score for s in sessions[-8:]],
            "achievements": ach_list,
        }

    def get_all_users_summary(self):
        users = self.db.query(User).all()
        summary = []
        for u in users:
            summary.append({
                "id": u.id,
                "login": u.login,
                "full_name": u.full_name,
                "role": u.role.name,
                "total_score": u.statistics.total_score if u.statistics else 0,
                "eco_rating": u.statistics.eco_rating if u.statistics else 50.0,
            })
        return summary

    def add_waste_item(self, name: str, marking: str, container_code: str, fact_text: str):
        cont = self.db.query(Container).filter(Container.code == container_code).first()
        if not cont:
            return False
        w = WasteType(
            container_id=cont.id,
            name=name.strip(),
            marking=marking.strip(),
            fact_text=fact_text.strip(),
            decay_years=50,
        )
        self.db.add(w)
        self.db.commit()
        return True

# Добавлена валидация статуса is_active при аутентификации
