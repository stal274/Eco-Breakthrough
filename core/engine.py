from database.db_manager import DBManager
from database.seed_data import seed


class GameEngine:
    def __init__(self):
        seed()
        self.db_manager = DBManager()
        self.current_user = None
        self.current_screen = "login"

    def login(self, login: str, password: str) -> bool:
        user_data = self.db_manager.authenticate(login, password)
        if user_data:
            self.current_user = user_data
            self.current_screen = "menu"
            return True
        return False

    def logout(self):
        self.current_user = None
        self.current_screen = "login"

    def switch_screen(self, screen_name: str):
        self.current_screen = screen_name

    def shutdown(self):
        self.db_manager.close()

# Стандартизированы имена экранов в GameEngine
