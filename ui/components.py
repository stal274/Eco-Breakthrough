import pygame


def hex_to_rgb(hex_color: str):
    hex_color = hex_color.lstrip("#")
    return tuple(int(hex_color[i:i + 2], 16) for i in (0, 2, 4))


class Button:
    def __init__(self, x: int, y: int, w: int, h: int, text: str, bg=(46, 125, 50), fg=(255, 255, 255)):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.bg = bg
        self.fg = fg

    def draw(self, surface, font):
        mouse_pos = pygame.mouse.get_pos()
        color = tuple(min(255, c + 18) for c in self.bg) if self.rect.collidepoint(mouse_pos) else self.bg
        pygame.draw.rect(surface, color, self.rect, border_radius=4)
        pygame.draw.rect(surface, (38, 50, 56), self.rect, width=1, border_radius=4)
        txt_surf = font.render(self.text, True, self.fg)
        txt_rect = txt_surf.get_rect(center=self.rect.center)
        surface.blit(txt_surf, txt_rect)

    def is_clicked(self, event) -> bool:
        return event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.rect.collidepoint(event.pos)


class TextInput:
    def __init__(self, x: int, y: int, w: int, h: int, placeholder: str = "", is_password: bool = False):
        self.rect = pygame.Rect(x, y, w, h)
        self.placeholder = placeholder
        self.is_password = is_password
        self.text = ""
        self.active = False

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.active = self.rect.collidepoint(event.pos)
        elif event.type == pygame.KEYDOWN and self.active:
            if event.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]
            elif event.key not in (pygame.K_RETURN, pygame.K_TAB, pygame.K_ESCAPE):
                if len(self.text) < 32 and event.unicode.isprintable():
                    self.text += event.unicode

    def draw(self, surface, font):
        border_c = (46, 125, 50) if self.active else (144, 164, 174)
        pygame.draw.rect(surface, (255, 255, 255), self.rect, border_radius=4)
        pygame.draw.rect(surface, border_c, self.rect, width=2, border_radius=4)

        if self.text:
            shown = "*" * len(self.text) if self.is_password else self.text
            txt_surf = font.render(shown, True, (33, 33, 33))
        else:
            txt_surf = font.render(self.placeholder, True, (158, 158, 158))

        surface.blit(txt_surf, (self.rect.x + 12, self.rect.y + (self.rect.h - txt_surf.get_height()) // 2))

# Улучшен визуальный отклик элементов управления

# Обеспечена скрытность ввода пароля в TextInput
