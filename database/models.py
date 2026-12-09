from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, Float, DateTime, ForeignKey, Text
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


class Role(Base):
    __tablename__ = "roles"
    id = Column(Integer, primary_key=True)
    name = Column(String(50), unique=True, nullable=False)
    permissions = Column(Text, nullable=False)
    users = relationship("User", back_populates="role")


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    role_id = Column(Integer, ForeignKey("roles.id"), nullable=False)
    login = Column(String(64), unique=True, nullable=False)
    full_name = Column(String(120), nullable=False)
    pass_hash = Column(String(128), nullable=False)
    is_active = Column(Boolean, default=True)

    role = relationship("Role", back_populates="users")
    sessions = relationship("GameSession", back_populates="user")
    statistics = relationship("Statistic", uselist=False, back_populates="user")
    settings = relationship("Setting", uselist=False, back_populates="user")


class Statistic(Base):
    __tablename__ = "statistics"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    total_score = Column(Integer, default=0)
    eco_rating = Column(Float, default=50.0)
    user = relationship("User", back_populates="statistics")


class Setting(Base):
    __tablename__ = "settings"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    sound_on = Column(Boolean, default=True)
    fullscreen = Column(Boolean, default=False)
    user = relationship("User", back_populates="settings")


class Level(Base):
    __tablename__ = "levels"
    id = Column(Integer, primary_key=True)
    title = Column(String(100), nullable=False)
    difficulty = Column(Integer, default=1)
    time_sec = Column(Integer, default=120)


class Container(Base):
    __tablename__ = "containers"
    id = Column(Integer, primary_key=True)
    code = Column(String(30), unique=True, nullable=False)
    label = Column(String(50), nullable=False)
    subtitle = Column(String(100), nullable=False)
    color_hex = Column(String(7), nullable=False)


class WasteType(Base):
    __tablename__ = "waste_types"
    id = Column(Integer, primary_key=True)
    container_id = Column(Integer, ForeignKey("containers.id"), nullable=False)
    name = Column(String(80), nullable=False)
    marking = Column(String(40), nullable=False)
    fact_text = Column(Text, nullable=False)
    decay_years = Column(Integer, default=10)
    container = relationship("Container")


class Task(Base):
    __tablename__ = "tasks"
    id = Column(Integer, primary_key=True)
    level_id = Column(Integer, ForeignKey("levels.id"), nullable=False)
    waste_id = Column(Integer, ForeignKey("waste_types.id"), nullable=False)
    reward_pts = Column(Integer, default=10)


class GameSession(Base):
    __tablename__ = "game_sessions"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    level_id = Column(Integer, ForeignKey("levels.id"), nullable=False)
    score = Column(Integer, default=0)
    played_at = Column(DateTime, default=datetime.utcnow)
    user = relationship("User", back_populates="sessions")


class Achievement(Base):
    __tablename__ = "achievements"
    id = Column(Integer, primary_key=True)
    title = Column(String(100), nullable=False)
    condition = Column(String(150), nullable=False)
    min_score = Column(Integer, default=50)


class UserAchievement(Base):
    __tablename__ = "user_achievements"
    user_id = Column(Integer, ForeignKey("users.id"), primary_key=True)
    ach_id = Column(Integer, ForeignKey("achievements.id"), primary_key=True)
    unlocked_at = Column(DateTime, default=datetime.utcnow)


class EduMaterial(Base):
    __tablename__ = "edu_materials"
    id = Column(Integer, primary_key=True)
    level_id = Column(Integer, ForeignKey("levels.id"), nullable=False)
    title = Column(String(120), nullable=False)
    fact_text = Column(Text, nullable=False)

# Проверены связи FK между таблицами roles и users
