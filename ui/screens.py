import pygame
from ui.components import Button, TextInput, hex_to_rgb
from core.sorting_logic import SortingGameSession
from core.simulator import EcoSimulator


class ScreenManager:
    def __init__(self, engine):
        self.engine = engine
        self.font_lg = pygame.font.SysFont("arial", 24, bold=True)
        self.font_md = pygame.font.SysFont("arial", 18, bold=True)
        self.font_sm = pygame.font.SysFont("arial", 15)
        self.font_xs = pygame.font.SysFont("arial", 13)

        # Экран входа
        self.login_input = TextInput(460, 270, 360, 42, "Логин (admin / manager / student)")
        self.pass_input = TextInput(460, 330, 360, 42, "Пароль", is_password=True)
        self.btn_login = Button(460, 395, 360, 44, "Войти в систему")
        self.login_error = ""

        # Главное меню
        self.btn_play_sort = Button(440, 220, 400, 48, "1. Мини-игра «Сортировка мусора»")
        self.btn_play_sim = Button(440, 285, 400, 48, "2. Экологический симулятор (СППР)")
        self.btn_profile = Button(440, 350, 400, 48, "3. Личный кабинет и статистика", bg=(25, 118, 210))
        self.btn_admin = Button(440, 415, 400, 48, "4. Панель менеджера / администратора", bg=(239, 108, 0))
        self.btn_logout = Button(440, 495, 400, 42, "Сменить пользователя", bg=(96, 125, 139))

        # Кнопка возврата
        self.btn_back = Button(1135, 16, 120, 34, "В меню [Esc]", bg=(69, 90, 100))

        # Состояние мини-игры
        self.sorting_session = None
        self.dragging = False
        self.item_rect = pygame.Rect(460, 175, 360, 145)
        self.btn_save_sort = Button(970, 82, 150, 34, "Сохранить счёт", bg=(46, 125, 50))

        # Состояние симулятора
        self.simulator = None
        self.sim_buttons = []
        self.btn_save_sim = Button(970, 82, 150, 34, "Завершить ход", bg=(46, 125, 50))

        # Админ-панель (добавление нового отхода)
        self.new_waste_name = TextInput(60, 470, 260, 38, "Название отхода")
        self.new_waste_mark = TextInput(335, 470, 140, 38, "Маркировка")
        self.new_waste_cont = TextInput(490, 470, 160, 38, "plastic/paper/glass/organic")
        self.new_waste_fact = TextInput(665, 470, 380, 38, "Образовательный факт")
        self.btn_add_waste = Button(1060, 470, 160, 38, "Добавить")
        self.admin_msg = ""

    def start_sorting_game(self):
        items = self.engine.db_manager.get_waste_items()
        dash = self.engine.db_manager.get_user_dashboard(self.engine.current_user["id"])
        self.sorting_session = SortingGameSession(items, initial_eco_index=dash["eco_rating"])
        self.item_rect.topleft = (460, 175)
        self.dragging = False

    def start_simulator(self):
        self.simulator = EcoSimulator()
        self.sim_buttons = []
        for idx, init_item in enumerate(self.simulator.initiatives):
            btn = Button(60, 270 + idx * 58, 620, 44, init_item.title, bg=(25, 118, 210))
            self.sim_buttons.append((btn, init_item.code))

    def handle_event(self, event):
        scr = self.engine.current_screen

        if scr == "login":
            self.login_input.handle_event(event)
            self.pass_input.handle_event(event)
            if self.btn_login.is_clicked(event) or (event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN):
                if self.engine.login(self.login_input.text, self.pass_input.text):
                    self.login_error = ""
                    self.pass_input.text = ""
                else:
                    self.login_error = "Неверный логин или пароль. Проверьте учётные данные."

        elif scr == "menu":
            if self.btn_play_sort.is_clicked(event):
                self.start_sorting_game()
                self.engine.switch_screen("sorting")
            elif self.btn_play_sim.is_clicked(event):
                self.start_simulator()
                self.engine.switch_screen("simulator")
            elif self.btn_profile.is_clicked(event):
                self.engine.switch_screen("profile")
            elif self.btn_admin.is_clicked(event) and self.engine.current_user["role"] in ("admin", "manager"):
                self.engine.switch_screen("admin")
            elif self.btn_logout.is_clicked(event):
                self.engine.logout()

        elif scr == "sorting":
            if self.btn_back.is_clicked(event) or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                self.engine.switch_screen("menu")
                return
            if self.btn_save_sort.is_clicked(event):
                self.engine.db_manager.save_session_result(
                    self.engine.current_user["id"],
                    self.sorting_session.score,
                    self.sorting_session.eco_index,
                )
                self.sorting_session.last_feedback = "[БД] Результаты сессии сохранены в личном кабинете."

            # Drag-and-drop карточки мусора
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self.item_rect.collidepoint(event.pos):
                    self.dragging = True
            elif event.type == pygame.MOUSEMOTION and self.dragging:
                self.item_rect.center = event.pos
            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1 and self.dragging:
                self.dragging = False
                containers = self.engine.db_manager.get_containers()
                for idx, c in enumerate(containers):
                    c_rect = pygame.Rect(60 + idx * 300, 445, 260, 220)
                    if c_rect.colliderect(self.item_rect):
                        self.sorting_session.evaluate_drop(c["code"])
                        break
                self.item_rect.topleft = (460, 175)

        elif scr == "simulator":
            if self.btn_back.is_clicked(event) or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                self.engine.switch_screen("menu")
                return
            for btn, code in self.sim_buttons:
                if btn.is_clicked(event):
                    self.simulator.apply_initiative(code)
            if self.btn_save_sim.is_clicked(event):
                pts = int(self.simulator.campus.eco_index)
                self.engine.db_manager.save_session_result(
                    self.engine.current_user["id"], pts, self.simulator.campus.eco_index
                )
                self.simulator.last_report = f"[БД] Итоги симуляции (+{pts} баллов) записаны в профиль."

        elif scr == "profile":
            if self.btn_back.is_clicked(event) or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                self.engine.switch_screen("menu")

        elif scr == "admin":
            if self.btn_back.is_clicked(event) or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                self.engine.switch_screen("menu")
                return
            self.new_waste_name.handle_event(event)
            self.new_waste_mark.handle_event(event)
            self.new_waste_cont.handle_event(event)
            self.new_waste_fact.handle_event(event)
            if self.btn_add_waste.is_clicked(event):
                ok = self.engine.db_manager.add_waste_item(
                    self.new_waste_name.text,
                    self.new_waste_mark.text,
                    self.new_waste_cont.text,
                    self.new_waste_fact.text,
                )
                if ok:
                    self.admin_msg = "Новая карточка отхода успешно добавлена в БД."
                    self.new_waste_name.text = ""
                    self.new_waste_mark.text = ""
                    self.new_waste_cont.text = ""
                    self.new_waste_fact.text = ""
                else:
                    self.admin_msg = "Ошибка: укажите корректный код бака (plastic, paper, glass, organic)."

    def draw(self, surface):
        self.draw_author_footer(surface)
        surface.fill((238, 243, 246))
        scr = self.engine.current_screen

        if scr == "login":
            self._draw_login(surface)
        elif scr == "menu":
            self._draw_menu(surface)
        elif scr == "sorting":
            self._draw_sorting(surface)
        elif scr == "simulator":
            self._draw_simulator(surface)
        elif scr == "profile":
            self._draw_profile(surface)
        elif scr == "admin":
            self._draw_admin(surface)

    def _draw_header(self, surface, title_text: str, right_text: str = "", show_back: bool = True):
        pygame.draw.rect(surface, (38, 50, 56), (0, 0, 1280, 66))
        t_surf = self.font_md.render(title_text, True, (255, 255, 255))
        surface.blit(t_surf, (25, 22))
        if right_text:
            r_surf = self.font_md.render(right_text, True, (165, 214, 167))
            surface.blit(r_surf, (1110 - r_surf.get_width(), 22))
        if show_back:
            self.btn_back.draw(surface, self.font_sm)

    def _draw_login(self, surface):
        pygame.draw.rect(surface, (27, 94, 32), (0, 0, 1280, 90))
        title = self.font_lg.render("Информационная система «Эко-Прорыв» — ЧОУ ВО «МУИВ»", True, (255, 255, 255))
        surface.blit(title, (640 - title.get_width() // 2, 30))

        pygame.draw.rect(surface, (255, 255, 255), (410, 180, 460, 320), border_radius=6)
        pygame.draw.rect(surface, (176, 190, 197), (410, 180, 460, 320), width=1, border_radius=6)

        lbl = self.font_md.render("Авторизация пользователя", True, (38, 50, 56))
        surface.blit(lbl, (640 - lbl.get_width() // 2, 210))

        self.login_input.draw(surface, self.font_sm)
        self.pass_input.draw(surface, self.font_sm)
        self.btn_login.draw(surface, self.font_md)

        if self.login_error:
            err = self.font_xs.render(self.login_error, True, (198, 40, 40))
            surface.blit(err, (640 - err.get_width() // 2, 455))

        hint = self.font_xs.render("Тестовые аккаунты: admin / EcoAdmin#2026 | manager / EcoManager#2026 | student / EcoUser#2026", True, (84, 110, 122))
        surface.blit(hint, (640 - hint.get_width() // 2, 525))

    def _draw_menu(self, surface):
        u = self.engine.current_user
        self._draw_header(
            surface,
            f"Главное меню  |  Пользователь: {u['full_name']} (Роль: {u['role']})",
            show_back=False
        )
        self.btn_play_sort.draw(surface, self.font_md)
        self.btn_play_sim.draw(surface, self.font_md)
        self.btn_profile.draw(surface, self.font_md)
        if u["role"] in ("admin", "manager"):
            self.btn_admin.draw(surface, self.font_md)
        self.btn_logout.draw(surface, self.font_sm)

    def _draw_sorting(self, surface):
        s = self.sorting_session
        self._draw_header(surface, "Уровень 1: Раздельный сбор отходов (Кампус МУИВ)", f"Счёт: {s.score}")

        # Шкала экологичности
        lbl = self.font_sm.render(f"Индекс экологичности кампуса: {s.eco_index:.1f} / 100", True, (38, 50, 56))
        surface.blit(lbl, (25, 90))
        pygame.draw.rect(surface, (207, 216, 220), (310, 88, 420, 22))
        pygame.draw.rect(surface, (67, 160, 71), (310, 88, int(420 * (s.eco_index / 100.0)), 22))
        self.btn_save_sort.draw(surface, self.font_sm)

        # Строка обратной связи
        fb_bg = (220, 237, 200) if s.last_status == "ok" else ((255, 205, 210) if s.last_status == "err" else (227, 242, 253))
        pygame.draw.rect(surface, fb_bg, (60, 355, 1160, 42), border_radius=4)
        fb_txt = self.font_sm.render(s.last_feedback[:115], True, (33, 33, 33))
        surface.blit(fb_txt, (80, 367))

        # 4 Контейнера
        containers = self.engine.db_manager.get_containers()
        for idx, c in enumerate(containers):
            cx = 60 + idx * 300
            rgb = hex_to_rgb(c["color_hex"])
            pygame.draw.rect(surface, rgb, (cx - 6, 425, 272, 22))
            pygame.draw.rect(surface, (255, 255, 255), (cx, 447, 260, 220))
            pygame.draw.rect(surface, rgb, (cx, 447, 260, 220), width=3)

            t1 = self.font_md.render(c["label"], True, rgb)
            t2 = self.font_xs.render(c["subtitle"], True, (66, 66, 66))
            surface.blit(t1, (cx + 130 - t1.get_width() // 2, 515))
            surface.blit(t2, (cx + 130 - t2.get_width() // 2, 550))

        # Перетаскиваемая карточка объекта
        pygame.draw.rect(surface, (255, 255, 255), self.item_rect, border_radius=6)
        pygame.draw.rect(surface, (25, 118, 210), self.item_rect, width=2, border_radius=6)
        h_txt = self.font_xs.render("Перетащите объект в контейнер:", True, (96, 125, 139))
        n_txt = self.font_md.render(s.current_item.name, True, (33, 33, 33))
        m_txt = self.font_sm.render(f"Маркировка: {s.current_item.marking}", True, (25, 118, 210))
        surface.blit(h_txt, (self.item_rect.centerx - h_txt.get_width() // 2, self.item_rect.y + 18))
        surface.blit(n_txt, (self.item_rect.centerx - n_txt.get_width() // 2, self.item_rect.y + 58))
        surface.blit(m_txt, (self.item_rect.centerx - m_txt.get_width() // 2, self.item_rect.y + 98))

    def _draw_simulator(self, surface):
        sim = self.simulator
        c = sim.campus
        self._draw_header(surface, "Экологический симулятор кампуса (СППР)", f"Ход: {min(c.step, c.max_steps)} / {c.max_steps}")
        self.btn_save_sim.draw(surface, self.font_sm)

        # Карточка текущих показателей
        pygame.draw.rect(surface, (255, 255, 255), (60, 85, 880, 110), border_radius=4)
        pygame.draw.rect(surface, (176, 190, 197), (60, 85, 880, 110), width=1, border_radius=4)

        metrics = [
            f"Доступный бюджет: {c.budget} у.е.",
            f"Несортированные отходы: {c.waste_tons} т/мес",
            f"Энергопотребление: {c.energy_kwh} кВт·ч",
            f"Индекс экологичности: {c.eco_index} / 100",
        ]
        for idx, m in enumerate(metrics):
            mx = 85 + (idx % 2) * 430
            my = 105 + (idx // 2) * 42
            surface.blit(self.font_md.render(m, True, (38, 50, 56)), (mx, my))

        lbl = self.font_md.render("Доступные управленческие решения:", True, (38, 50, 56))
        surface.blit(lbl, (60, 230))
        for btn, _ in self.sim_buttons:
            btn.draw(surface, self.font_sm)

        # Сводка последствий
        pygame.draw.rect(surface, (232, 245, 233), (60, 530, 1160, 60), border_radius=4)
        pygame.draw.rect(surface, (67, 160, 71), (60, 530, 1160, 60), width=1, border_radius=4)
        rep = self.font_sm.render(sim.last_report[:115], True, (27, 94, 32))
        surface.blit(rep, (80, 550))

    def _draw_profile(self, surface):
        u = self.engine.current_user
        dash = self.engine.db_manager.get_user_dashboard(u["id"])
        self._draw_header(surface, f"Личный кабинет  |  {u['full_name']}", f"Всего баллов: {dash['total_score']}")

        # Левая панель: график сессий
        pygame.draw.rect(surface, (255, 255, 255), (30, 90, 600, 590), border_radius=4)
        surface.blit(self.font_md.render("Динамика набранных баллов по сессиям", True, (38, 50, 56)), (55, 115))

        hist = dash["scores_history"] or [0]
        pygame.draw.line(surface, (120, 144, 156), (90, 580), (580, 580), 2)
        pygame.draw.line(surface, (120, 144, 156), (90, 180), (90, 580), 2)
        max_val = max(max(hist), 100)
        pts = []
        for idx, val in enumerate(hist):
            px = 120 + idx * (430 // max(1, len(hist) - 1)) if len(hist) > 1 else 300
            py = 580 - int((val / max_val) * 360)
            pts.append((px, py))
            pygame.draw.circle(surface, (46, 125, 50), (px, py), 6)
            v_lbl = self.font_xs.render(str(val), True, (33, 33, 33))
            surface.blit(v_lbl, (px - 10, py - 22))
        if len(pts) > 1:
            pygame.draw.lines(surface, (46, 125, 50), False, pts, 3)

        # Правая панель: прогресс и достижения
        pygame.draw.rect(surface, (255, 255, 255), (655, 90, 595, 590), border_radius=4)
        surface.blit(self.font_md.render("Индекс экологической культуры", True, (38, 50, 56)), (680, 115))

        eco_pct = dash["eco_rating"]
        surface.blit(self.font_sm.render(f"Текущий уровень: {eco_pct:.1f} %", True, (46, 125, 50)), (680, 155))
        pygame.draw.rect(surface, (236, 239, 241), (680, 185, 540, 22))
        pygame.draw.rect(surface, (46, 125, 50), (680, 185, int(540 * (eco_pct / 100.0)), 22))

        surface.blit(self.font_md.render("Достижения обучающегося", True, (38, 50, 56)), (680, 245))
        for idx, ach in enumerate(dash["achievements"]):
            ay = 290 + idx * 65
            bg = (232, 245, 233) if ach["unlocked"] else (245, 245, 245)
            status = "[Получено]" if ach["unlocked"] else "[Закрыто]"
            pygame.draw.rect(surface, bg, (680, ay, 540, 50), border_radius=4)
            surface.blit(self.font_sm.render(f"{status} {ach['title']} — {ach['condition']}", True, (33, 33, 33)), (695, ay + 15))

    def _draw_admin(self, surface):
        u = self.engine.current_user
        self._draw_header(surface, f"Панель управления ({u['role']})", "Сводная статистика и контент")

        # Таблица пользователей
        pygame.draw.rect(surface, (255, 255, 255), (30, 85, 1220, 310), border_radius=4)
        surface.blit(self.font_md.render("Сводная статистика пользователей системы", True, (38, 50, 56)), (55, 105))

        users = self.engine.db_manager.get_all_users_summary()
        for idx, usr in enumerate(users):
            uy = 150 + idx * 38
            line = f"ID: {usr['id']}  |  Логин: {usr['login']}  |  ФИО: {usr['full_name']}  |  Роль: {usr['role']}  |  Баллы: {usr['total_score']}  |  Рейтинг: {usr['eco_rating']}%"
            surface.blit(self.font_sm.render(line, True, (33, 33, 33)), (55, uy))

        # Добавление нового отхода
        pygame.draw.rect(surface, (255, 255, 255), (30, 415, 1220, 160), border_radius=4)
        surface.blit(self.font_md.render("Добавление новой карточки отхода в банк заданий", True, (38, 50, 56)), (55, 430))
        self.new_waste_name.draw(surface, self.font_xs)
        self.new_waste_mark.draw(surface, self.font_xs)
        self.new_waste_cont.draw(surface, self.font_xs)
        self.new_waste_fact.draw(surface, self.font_xs)
        self.btn_add_waste.draw(surface, self.font_sm)

        if self.admin_msg:
            surface.blit(self.font_sm.render(self.admin_msg, True, (46, 125, 50)), (55, 525))

# Скорректированы отступы на экране входа

# Добавлена обработка событий MOUSEBUTTONDOWN / MOUSEBUTTONUP

# Устранена ошибка регистрации второго объекта в зоне бака (S3)

# Добавлены статусы ok / err для информационной панели

# Добавлен линейный график по последним 8 игровым сессиям

# Визуализированы статусы выполнения достижений

# Доступ к экрану admin ограничен ролями admin и manager

# Реализовано сохранение новых материалов в БД через интерфейс

# Подобраны контрастные цвета и размеры шрифтов

    def draw_author_footer(self, surface):
        """Отрисовка информации об авторе и теме ВКР в нижней части экрана."""
        font_info = pygame.font.SysFont("Arial", 14)
        text = "Автор: Плющай Павел Александрович | ВКР: Разработка ИС для формирования экологической культуры обучающихся (МУИВ)"
        lbl = font_info.render(text, True, (90, 105, 115))
        surface.blit(lbl, (20, surface.get_height() - 26))