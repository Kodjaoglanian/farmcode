import pygame
from typing import Callable, Tuple, Optional

pygame.font.init()

FONT_SMALL = pygame.font.SysFont("segoeui", 14)
FONT_MED = pygame.font.SysFont("segoeui", 16)
FONT_LARGE = pygame.font.SysFont("segoeui", 18, bold=True)
FONT_ICON = pygame.font.SysFont("segoeuiemoji", 20)

class Button:
    def __init__(self, rect: pygame.Rect, text: str, on_click: Callable, tooltip: str = "", enabled: bool = True, icon: str = ""):
        self.rect = rect
        self.text = text
        self.on_click = on_click
        self.tooltip = tooltip
        self.enabled = enabled
        self.hover = False
        self.icon = icon

    def draw(self, surf: pygame.Surface):
        # Cores com gradiente
        if not self.enabled:
            color_top = (45, 45, 50)
            color_bottom = (35, 35, 40)
            border_color = (60, 60, 65)
            text_color = (120, 120, 120)
        elif self.hover:
            color_top = (85, 110, 160)
            color_bottom = (65, 90, 140)
            border_color = (110, 140, 200)
            text_color = (255, 255, 255)
        else:
            color_top = (60, 75, 95)
            color_bottom = (45, 60, 80)
            border_color = (85, 100, 120)
            text_color = (240, 240, 240)
        
        # Desenhar gradiente simples (duas metades)
        top_rect = pygame.Rect(self.rect.x, self.rect.y, self.rect.width, self.rect.height // 2)
        bottom_rect = pygame.Rect(self.rect.x, self.rect.y + self.rect.height // 2, self.rect.width, self.rect.height - self.rect.height // 2)
        pygame.draw.rect(surf, color_top, top_rect)
        pygame.draw.rect(surf, color_bottom, bottom_rect)
        
        # Borda com cantos arredondados
        pygame.draw.rect(surf, border_color, self.rect, 2, border_radius=4)
        
        # Ícone + texto
        x_offset = self.rect.x + 8
        if self.icon:
            icon_surf = FONT_ICON.render(self.icon, True, text_color)
            surf.blit(icon_surf, (x_offset, self.rect.y + (self.rect.height - icon_surf.get_height()) // 2))
            x_offset += icon_surf.get_width() + 4
        
        txt_surf = FONT_SMALL.render(self.text, True, text_color)
        surf.blit(txt_surf, (x_offset, self.rect.y + (self.rect.height - txt_surf.get_height()) // 2))

    def handle_event(self, event, tooltip_mgr: Optional['TooltipManager']=None):
        if event.type == pygame.MOUSEMOTION:
            self.hover = self.rect.collidepoint(event.pos)
            if tooltip_mgr and self.hover and self.tooltip:
                tooltip_mgr.set(self.tooltip, (event.pos[0]+12, event.pos[1]+12))
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.enabled:
            if self.rect.collidepoint(event.pos):
                self.on_click()

class Label:
    def __init__(self, pos: Tuple[int,int], text: str, color=(220,220,220), icon: str = "", font_size: str = "small"):
        self.pos = pos
        self.text = text
        self.color = color
        self.icon = icon
        self.font = FONT_SMALL if font_size == "small" else (FONT_LARGE if font_size == "large" else FONT_MED)
    
    def draw(self, surf: pygame.Surface):
        x_offset = self.pos[0]
        if self.icon:
            icon_surf = FONT_ICON.render(self.icon, True, self.color)
            surf.blit(icon_surf, (x_offset, self.pos[1]))
            x_offset += icon_surf.get_width() + 4
        txt_surf = self.font.render(self.text, True, self.color)
        surf.blit(txt_surf, (x_offset, self.pos[1]))

class ProgressBar:
    def __init__(self, rect: pygame.Rect, progress: float = 0.0, color=(100,180,100), show_percent: bool = False):
        self.rect = rect
        self.progress = progress
        self.color = color
        self.show_percent = show_percent
    
    def draw(self, surf: pygame.Surface):
        # Fundo escuro
        pygame.draw.rect(surf, (35, 35, 40), self.rect, border_radius=3)
        
        # Barra de progresso com gradiente
        fill_w = int(self.rect.width * max(0.0, min(1.0, self.progress)))
        if fill_w > 0:
            fill_rect = pygame.Rect(self.rect.x, self.rect.y, fill_w, self.rect.height)
            # Gradiente simples
            top_half = pygame.Rect(fill_rect.x, fill_rect.y, fill_rect.width, fill_rect.height // 2)
            bottom_half = pygame.Rect(fill_rect.x, fill_rect.y + fill_rect.height // 2, fill_rect.width, fill_rect.height - fill_rect.height // 2)
            
            color_light = tuple(min(255, c + 30) for c in self.color)
            pygame.draw.rect(surf, color_light, top_half)
            pygame.draw.rect(surf, self.color, bottom_half)
        
        # Borda
        pygame.draw.rect(surf, (120, 120, 130), self.rect, 1, border_radius=3)
        
        # Texto de porcentagem
        if self.show_percent:
            percent_text = f"{int(self.progress * 100)}%"
            txt_surf = FONT_SMALL.render(percent_text, True, (255, 255, 255))
            txt_x = self.rect.x + (self.rect.width - txt_surf.get_width()) // 2
            txt_y = self.rect.y + (self.rect.height - txt_surf.get_height()) // 2
            surf.blit(txt_surf, (txt_x, txt_y))

class Tab:
    def __init__(self, name: str):
        self.name = name
        self.widgets = []  # list of drawables with draw(surf)
    def add(self, widget):
        self.widgets.append(widget)
    def clear(self):
        self.widgets = []
    def draw(self, surf: pygame.Surface):
        for w in self.widgets:
            w.draw(surf)

class TooltipManager:
    def __init__(self):
        self.text: Optional[str] = None
        self.pos: Tuple[int,int] = (0,0)
    def set(self, text: str, pos: Tuple[int,int]):
        self.text = text
        self.pos = pos
    def clear(self):
        self.text = None
    def draw(self, surf: pygame.Surface):
        if self.text:
            txt_surf = FONT_SMALL.render(self.text, True, (10,10,10))
            bg_rect = txt_surf.get_rect()
            bg_rect.topleft = self.pos
            pygame.draw.rect(surf, (230,230,160), bg_rect)
            pygame.draw.rect(surf, (80,80,40), bg_rect, 1)
            surf.blit(txt_surf, bg_rect.topleft)

def generate_icon(size: int, pattern: int) -> pygame.Surface:
    surf = pygame.Surface((size,size))
    surf.fill((20,20,20))
    for x in range(size):
        for y in range(size):
            if (x*y + pattern) % (pattern+3) == 0:
                surf.set_at((x,y), (120+pattern*10 % 255, 80, 40))
    pygame.draw.rect(surf, (200,200,200), (0,0,size,size), 1)
    return surf
