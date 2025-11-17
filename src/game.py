import logging
import time
from typing import Dict, List

import pygame

from data_models import (
    Achievement,
    CraftRecipe,
    Mission,
    NotificationEntry,
    PlayerProfile,
    QuickAction,
    Research,
    Resource,
    Sector,
    TutorialStep,
    Upgrade,
)
from systems.achievements import AchievementSystem
from systems.boosts import BoostSystem
from systems.caravans import CaravanSystem
from systems.combo import ComboSystem
from systems.crafting import CraftingSystem
from systems.daily_challenges import DailyChallengeSystem
from systems.decay import DecaySystem
from systems.disasters import DisasterSystem
from systems.events import EventSystem as SectorEventSystem
from systems.events_system import EventSystem as DynamicEventSystem
from systems.insurance import InsuranceSystem
from systems.loans import LoanSystem
from systems.maintenance import MaintenanceSystem
from systems.market import MarketSystem
from systems.missions import MissionSystem
from systems.prestige import PrestigeSystem
from systems.quick_actions import QuickActionSystem
from systems.research import ResearchSystem
from systems.resources import ResourceSystem
from systems.salaries import SalarySystem
from systems.save_load import SAVE_FILE, load_game, save_game
from systems.taxes import TaxSystem
from systems.tutorial import TutorialSystem
from systems.upgrades import UpgradeSystem
from systems.workers import WorkerSystem
from ui import Button, Label, ProgressBar, TooltipManager


WINDOW_W = 1280
WINDOW_H = 720
OBJECTIVE_BAR_HEIGHT = 64
NOTIFICATION_PANEL_HEIGHT = 140
TAB_BUTTON_WIDTH = 100
TAB_BUTTON_HEIGHT = 28
TAB_BUTTON_SPACING = 5
TAB_BAR_Y = 5
TAB_ARROW_WIDTH = 28
TAB_ARROW_PADDING = 5
TAB_SCROLL_STEP = TAB_BUTTON_WIDTH + TAB_BUTTON_SPACING
CONTENT_SCROLL_PADDING = 16
CONTENT_SCROLL_STEP = 32
CONTENT_SCROLLBAR_WIDTH = 10
TAB_BUTTON_WIDTH = 100
TAB_BUTTON_HEIGHT = 28
TAB_BUTTON_SPACING = 5
TAB_BAR_Y = 5
TAB_ARROW_WIDTH = 28
TAB_ARROW_PADDING = 5
TAB_SCROLL_STEP = TAB_BUTTON_WIDTH + TAB_BUTTON_SPACING

TAB_NAMES = [
    "Recursos",
    "Produção",
    "Setores",
    "Pesquisa",
    "Trabalhadores",
    "Caravanas",
    "Prestígio",
    "Finanças",
    "Seguros",
    "Empréstimos",
    "Boosts",
    "Desafios",
    "Mercado",
    "Oficina",
    "Estatísticas",
    "Missões",
    "Perfil",
    "Configurações",
    "Ajuda",
]

ICONS = {
    "Graos": "🌾",
    "Minerio": "⛏️",
    "Madeira": "🪵",
    "Moedas": "💰",
    "Artefato": "🛠️",
    "Gemas": "💎",
    "Energia": "⚡",
    "Populacao": "👥",
    "Fazenda": "🌾",
    "Mina": "⛏️",
    "Serra": "🪓",
    "MinaGemas": "💎",
    "Usina": "⚡",
    "Vila": "🏘️",
}


class Game:
    def __init__(self):
        pygame.init()
        self.base_resolution = (WINDOW_W, WINDOW_H)
        self.window_size = self.base_resolution
        self.display_surface = None
        self.display_scale = (1.0, 1.0)
        self.fullscreen = False  # Controle de tela cheia
        self._set_display_mode(fullscreen=False)
        self.screen = pygame.Surface(self.base_resolution).convert_alpha()
        pygame.display.set_caption("Idle Gerencial")
        self.clock = pygame.time.Clock()
        self.running = True
        self.active_tab = TAB_NAMES[0]
        self.active_buttons: List[Button] = []
        logging.basicConfig(level=logging.INFO, format="[%(asctime)s] %(message)s")
        logging.info("Jogo iniciado")

        self.resources: Dict[str, Resource] = {
            "Graos": Resource("Grãos", amount=0),
            "Minerio": Resource("Minério", amount=0),
            "Madeira": Resource("Madeira", amount=0),
            "Moedas": Resource("Moedas", amount=100),  # Reduzido de 200 para 100
            "Artefato": Resource("Artefato", amount=0),
            "Gemas": Resource("Gemas", amount=0),
            "Energia": Resource("Energia", amount=0),
            "Populacao": Resource("População", amount=5),  # Reduzido de 10 para 5
        }
        self.sectors: Dict[str, Sector] = {
            "Fazenda": Sector("Fazenda", base_output={"Graos": 1.2}, activation_cost={"Moedas": 80}),  # Produção reduzida, custo dobrado
            "Mina": Sector("Mina", base_output={"Minerio": 0.8}, activation_cost={"Moedas": 120}),
            "Serra": Sector("Serra", base_output={"Madeira": 1.0}, activation_cost={"Moedas": 100}),
            "MinaGemas": Sector("Mina de Gemas", base_output={"Gemas": 0.3}, activation_cost={"Moedas": 300, "Minerio": 150}),
            "Usina": Sector("Usina", base_output={"Energia": 1.5}, activation_cost={"Moedas": 400, "Madeira": 120}),
            "Vila": Sector("Vila", base_output={"Populacao": 0.5}, activation_cost={"Moedas": 250, "Madeira": 100}),
        }
        self.upgrades: Dict[str, Upgrade] = {
            "ImpulsoProd": Upgrade(
                "ImpulsoProd",
                "Impulso de Produção",
                "Multiplica a produção geral",
                cost_curve={"Moedas": 120},
            ),
            "Eficiencia": Upgrade(
                "Eficiencia",
                "Eficiência",
                "Bônus cumulativo pequeno",
                cost_curve={"Moedas": 180},
            ),
        }
        self.recipes: Dict[str, CraftRecipe] = {
            "ArtefatoBasico": CraftRecipe(
                "ArtefatoBasico",
                inputs={"Graos": 60, "Madeira": 12},
                outputs={"Artefato": 1},
                time_sec=10.0,
            )
        }
        self.achievements: Dict[str, Achievement] = {
            "ach_graos_1k": Achievement("ach_graos_1k", "Colha 1000 Grãos", {"Graos": 1000}),
            "ach_tempo_5m": Achievement("ach_tempo_5m", "Jogue por 5 minutos", {"play_time_sec": 300}),
        }
        self.missions: Dict[str, Mission] = {
            "diaria_graos": Mission("diaria_graos", "Alcance 500 Grãos hoje", {"Graos": 500}),
            "diaria_minerio": Mission("diaria_minerio", "Alcance 300 Minério hoje", {"Minerio": 300}),
        }
        self.profile = PlayerProfile()
        self.quick_actions: Dict[str, QuickAction] = {
            "colher": QuickAction("colher", "Colher", {"Graos": 15}, cooldown=4.0, description="Colhe grãos manualmente."),
            "minerar": QuickAction("minerar", "Minerar", {"Minerio": 10}, cooldown=5.0, description="Extrai minério instantaneamente."),
            "cortar": QuickAction(
                "cortar",
                "Cortar Madeira",
                {"Madeira": 12},
                cooldown=3.5,
                description="Corta madeira manualmente.",
            ),
        }
        tutorial_steps = [
            TutorialStep(
                "passo_acoes",
                "Use uma ação rápida para gerar seus primeiros recursos.",
                "quick_action",
                "Clique em Colher, Minerar ou Cortar.",
            ),
            TutorialStep(
                "passo_setores",
                "Abra a aba Setores para ativar a produção automática.",
                "tab_setores",
                "Clique na aba Setores no topo.",
            ),
            TutorialStep(
                "passo_ativar",
                "Ative um setor para iniciar a produção automática.",
                "sector_activate",
                "Na aba Setores, use o botão Ativar.",
            ),
            TutorialStep(
                "passo_producao",
                "Confira a aba Produção para visualizar os ganhos.",
                "tab_producao",
                "Abra a aba Produção para acompanhar as taxas.",
            ),
            TutorialStep(
                "passo_upgrade",
                "Evolua um setor para ampliar a produção.",
                "sector_upgrade",
                "Na aba Setores, clique em Evoluir quando tiver recursos.",
            ),
            TutorialStep(
                "passo_craft",
                "Inicie uma receita na Oficina.",
                "craft_start",
                "Abra a aba Oficina e clique em Forjar Artefato.",
            ),
            TutorialStep(
                "passo_missao",
                "Complete uma missão diária.",
                "mission_complete",
                "Acompanhe as metas na aba Missões.",
            ),
        ]
        self.tutorial_sys = TutorialSystem(tutorial_steps)
        self.notifications: List[NotificationEntry] = []
        self.notification_limit = 6
        
        # Sistema de Pesquisa
        self.researches: Dict[str, Research] = {
            "agricultura_avancada": Research(
                "agricultura_avancada",
                "Agricultura Avançada",
                "+25% produção de Grãos",
                {"Moedas": 100, "Graos": 50},
                time_sec=20.0,
            ),
            "mineracao_profunda": Research(
                "mineracao_profunda",
                "Mineração Profunda",
                "+25% produção de Minério",
                {"Moedas": 150, "Minerio": 40},
                time_sec=25.0,
            ),
            "gemologia": Research(
                "gemologia",
                "Gemologia",
                "Desbloqueia Mina de Gemas",
                {"Moedas": 200, "Minerio": 80},
                time_sec=30.0,
                prerequisites=["mineracao_profunda"],
            ),
            "energia_renovavel": Research(
                "energia_renovavel",
                "Energia Renovável",
                "Desbloqueia Usina",
                {"Moedas": 300, "Madeira": 100},
                time_sec=35.0,
            ),
        }

        self.res_sys = ResourceSystem(self.resources, self.sectors)
        self.upg_sys = UpgradeSystem(self.upgrades, self.sectors)
        self.craft_sys = CraftingSystem(self.recipes, self.resources)
        self.market_sys = MarketSystem(self.resources, currency_key="Moedas")
        self.event_sys = SectorEventSystem(self.sectors, on_event=self.push_notification)
        self.research_sys = ResearchSystem(self.researches, self.resources, on_complete=self.on_research_complete)
        self.mission_sys = MissionSystem(
            self.missions,
            self.resources,
            on_complete=self.on_mission_complete,
        )
        self.ach_sys = AchievementSystem(self.achievements, self.resources, self.profile)
        self.quick_action_sys = QuickActionSystem(
            self.quick_actions,
            self.resources,
            self.profile,
            on_trigger=self.on_quick_action_triggered,
        )
        
        # Novos sistemas
        self.prestige_sys = PrestigeSystem(self.resources, self.sectors)
        self.worker_sys = WorkerSystem(self.resources, on_auto_click=self.on_worker_auto_click)
        self.caravan_sys = CaravanSystem(self.resources, on_arrival=self.on_caravan_arrival)
        self.dynamic_event_sys = DynamicEventSystem(self.resources, on_event_start=self.on_dynamic_event)
        
        # Inicializar boost system primeiro
        self.boost_sys = BoostSystem(self.resources, on_boost_activated=self.on_boost_activated)
        
        # Sistemas de dificuldade (passando boost_system para obter benefícios)
        self.tax_sys = TaxSystem(self.resources, self.sectors, on_tax_collected=self.on_tax_collected, boost_system=self.boost_sys)
        self.maintenance_sys = MaintenanceSystem(self.resources, self.sectors, on_maintenance_failed=self.on_maintenance_failed, boost_system=self.boost_sys)
        self.disaster_sys = DisasterSystem(self.resources, self.sectors, on_disaster=self.on_disaster)
        self.salary_sys = SalarySystem(self.resources, self.worker_sys, on_salary_paid=self.on_salary_paid, on_salary_failed=self.on_salary_failed, boost_system=self.boost_sys)
        self.decay_sys = DecaySystem(self.resources, on_decay=self.on_decay)
        self.insurance_sys = InsuranceSystem(self.resources, on_insurance_bought=self.on_insurance_bought)
        self.loan_sys = LoanSystem(self.resources, on_loan_taken=self.on_loan_taken, on_payment_made=self.on_payment_made, on_loan_defaulted=self.on_loan_defaulted)
        
        # Sistemas extras para engajamento
        self.combo_sys = ComboSystem(self.resources, on_combo_level_up=self.on_combo_level_up)
        self.daily_challenge_sys = DailyChallengeSystem(self.resources, on_challenge_complete=self.on_challenge_complete)
        
        # Conectar seguro ao sistema de desastres
        self.disaster_sys.insurance_system = self.insurance_sys

        load_game(
            SAVE_FILE,
            self.resources,
            self.sectors,
            self.upgrades,
            self.recipes,
            self.achievements,
            self.missions,
            self.profile,
        )

        self.tab_scroll_offset = 0
        self.tab_area_rect = pygame.Rect(0, 0, 0, 0)
        self.tab_left_arrow_rect = pygame.Rect(0, 0, 0, 0)
        self.tab_right_arrow_rect = pygame.Rect(0, 0, 0, 0)
        self.tab_buttons: List[Button] = []
        for name in TAB_NAMES:
            rect = pygame.Rect(0, TAB_BAR_Y, TAB_BUTTON_WIDTH, TAB_BUTTON_HEIGHT)
            self.tab_buttons.append(
                Button(rect, name, lambda n=name: self.switch_tab(n), tooltip=f"Abrir aba {name}")
            )
        self.tab_total_width = len(self.tab_buttons) * (TAB_BUTTON_WIDTH + TAB_BUTTON_SPACING) - TAB_BUTTON_SPACING
        self.content_scroll_offset = 0
        self.content_scroll_max = 0
        self.tooltip_mgr = TooltipManager()
        self.last_save_time = time.time()
        self.push_notification("Bem-vindo! Use as ações rápidas para começar.")

    def switch_tab(self, name: str):
        self.active_tab = name
        if name == "Produção":
            self.tutorial_sys.notify("tab_producao")
        if name == "Setores":
            self.tutorial_sys.notify("tab_setores")

    def run(self):
        while self.running:
            dt = self.clock.tick(60) / 1000.0
            self.handle_events()
            self.update(dt)
            self.draw()
        save_game(
            SAVE_FILE,
            self.resources,
            self.sectors,
            self.upgrades,
            self.recipes,
            self.achievements,
            self.missions,
            self.profile,
        )
        pygame.quit()

    def handle_events(self):
        self.tooltip_mgr.clear()
        self._layout_tab_bar()
        for event in pygame.event.get():
            ui_event = self._scale_mouse_event(event)
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.VIDEORESIZE:
                self._resize_display(event.w, event.h)
                self._layout_tab_bar()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    if self.tab_left_arrow_rect.collidepoint(ui_event.pos):
                        self._scroll_tab_bar(-TAB_SCROLL_STEP)
                        self._layout_tab_bar()
                    elif self.tab_right_arrow_rect.collidepoint(ui_event.pos):
                        self._scroll_tab_bar(TAB_SCROLL_STEP)
                        self._layout_tab_bar()
                elif event.button == 4:
                    self._scroll_content(-CONTENT_SCROLL_STEP)
                elif event.button == 5:
                    self._scroll_content(CONTENT_SCROLL_STEP)
            for button in self.tab_buttons:
                button.handle_event(ui_event, self.tooltip_mgr)
            for button in self.active_buttons:
                button.handle_event(ui_event, self.tooltip_mgr)
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                elif event.key == pygame.K_s:
                    save_game(
                        SAVE_FILE,
                        self.resources,
                        self.sectors,
                        self.upgrades,
                        self.recipes,
                        self.achievements,
                        self.missions,
                        self.profile,
                    )
                    self.push_notification("Progresso salvo manualmente.")
                elif event.key == pygame.K_F1:
                    self.tutorial_sys.reset()
                    self.push_notification("Tutorial reiniciado (F1).")
                elif event.key == pygame.K_F11:
                    self.toggle_fullscreen()
                elif event.key == pygame.K_h:
                    if self.tutorial_sys.current_step():
                        self.tutorial_sys.skip()
                        self.push_notification("Tutorial oculto. Pressione F1 para reabrir.")
                    else:
                        self.tutorial_sys.reset()
                        self.push_notification("Tutorial reaberto.")

    def toggle_fullscreen(self):
        """Alterna entre modo janela e tela cheia escalada."""
        self.fullscreen = not self.fullscreen
        self._set_display_mode(self.fullscreen)
        if self.fullscreen:
            self.push_notification("🖥️ Tela Cheia ativada! (F11 para janela)")
        else:
            self.push_notification("🪟 Janela normal ativada! (F11 para tela cheia)")

    def _set_display_mode(self, fullscreen: bool):
        if fullscreen:
            self.display_surface = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
            self._update_display_scale()
        else:
            self._apply_windowed_mode(self.window_size)

    def _apply_windowed_mode(self, size):
        width = max(size[0], 200)
        height = max(size[1], 200)
        self.window_size = (width, height)
        self.display_surface = pygame.display.set_mode(self.window_size, pygame.RESIZABLE)
        self._update_display_scale()

    def _update_display_scale(self):
        if not self.display_surface:
            self.display_scale = (1.0, 1.0)
            return
        dw, dh = self.display_surface.get_size()
        bw, bh = self.base_resolution
        if bw == 0 or bh == 0:
            self.display_scale = (1.0, 1.0)
        else:
            self.display_scale = (dw / bw, dh / bh)

    def _present_frame(self):
        if not self.display_surface:
            return
        target_size = self.display_surface.get_size()
        if target_size == self.base_resolution:
            self.display_surface.blit(self.screen, (0, 0))
        else:
            scaled = pygame.transform.scale(self.screen, target_size)
            self.display_surface.blit(scaled, (0, 0))
        pygame.display.flip()

    def _layout_tab_bar(self):
        left_rect = pygame.Rect(5, TAB_BAR_Y, TAB_ARROW_WIDTH, TAB_BUTTON_HEIGHT)
        right_rect = pygame.Rect(WINDOW_W - TAB_ARROW_WIDTH - 5, TAB_BAR_Y, TAB_ARROW_WIDTH, TAB_BUTTON_HEIGHT)
        tab_area_x = left_rect.right + TAB_ARROW_PADDING
        tab_area_width = max(0, right_rect.left - TAB_ARROW_PADDING - tab_area_x)
        self.tab_area_rect = pygame.Rect(tab_area_x, TAB_BAR_Y, tab_area_width, TAB_BUTTON_HEIGHT)
        total_width = len(self.tab_buttons) * (TAB_BUTTON_WIDTH + TAB_BUTTON_SPACING) - TAB_BUTTON_SPACING
        self.tab_total_width = total_width
        visible_width = max(0, self.tab_area_rect.width)
        self.tab_max_offset = max(0, total_width - visible_width)
        self.tab_scroll_offset = min(self.tab_max_offset, max(0, self.tab_scroll_offset))
        self.tab_left_arrow_rect = left_rect
        self.tab_right_arrow_rect = right_rect
        for index, button in enumerate(self.tab_buttons):
            button.rect.x = tab_area_x + index * (TAB_BUTTON_WIDTH + TAB_BUTTON_SPACING) - self.tab_scroll_offset
            button.rect.y = TAB_BAR_Y
            button.rect.width = TAB_BUTTON_WIDTH
            button.rect.height = TAB_BUTTON_HEIGHT

    def _scroll_tab_bar(self, delta: int):
        if not self.tab_area_rect.width:
            return
        new_offset = self.tab_scroll_offset + delta
        self.tab_scroll_offset = min(self.tab_max_offset, max(0, new_offset))

    def _scroll_content(self, delta: int):
        if self.content_scroll_max <= 0:
            return
        new_offset = self.content_scroll_offset + delta
        self.content_scroll_offset = max(0, min(self.content_scroll_max, new_offset))

    def _draw_tab_bar(self):
        self._layout_tab_bar()
        self._draw_tab_arrow(self.tab_left_arrow_rect, "left", self.tab_scroll_offset > 0)
        self._draw_tab_arrow(self.tab_right_arrow_rect, "right", self.tab_scroll_offset < self.tab_max_offset)
        if self.tab_area_rect.width <= 0:
            return
        previous_clip = self.screen.get_clip()
        self.screen.set_clip(self.tab_area_rect)
        for button in self.tab_buttons:
            button.draw(self.screen)
        self.screen.set_clip(previous_clip)

    def _draw_tab_arrow(self, rect: pygame.Rect, direction: str, enabled: bool):
        bg_color = (85, 95, 120) if enabled else (50, 55, 70)
        border_color = (140, 150, 190) if enabled else (80, 80, 90)
        pygame.draw.rect(self.screen, bg_color, rect, border_radius=6)
        pygame.draw.rect(self.screen, border_color, rect, 2, border_radius=6)
        arrow_color = (240, 240, 240) if enabled else (165, 165, 165)
        cx, cy = rect.center
        offset = 5
        if direction == "left":
            points = [(cx - offset, cy), (cx + 2, cy - 5), (cx + 2, cy + 5)]
        else:
            points = [(cx + offset, cy), (cx - 2, cy - 5), (cx - 2, cy + 5)]
        pygame.draw.polygon(self.screen, arrow_color, points)

    def _draw_content_scrollbar(self, area: pygame.Rect, content_height: float, visible_height: float):
        if self.content_scroll_max <= 0 or visible_height <= 0 or content_height <= visible_height:
            return
        track_height = area.height - 10
        track_rect = pygame.Rect(area.right + 4, area.y + 5, CONTENT_SCROLLBAR_WIDTH - 6, track_height)
        pygame.draw.rect(self.screen, (30, 30, 36), track_rect, border_radius=4)
        pygame.draw.rect(self.screen, (70, 70, 90), track_rect, 1, border_radius=4)
        thumb_height = max(20, int(track_height * (visible_height / max(content_height, visible_height))))
        available_space = max(1, track_height - thumb_height)
        thumb_offset = int((available_space * self.content_scroll_offset) / max(1, self.content_scroll_max))
        thumb_y = track_rect.y + thumb_offset
        thumb_rect = pygame.Rect(track_rect.x + 1, thumb_y, track_rect.width - 2, thumb_height)
        pygame.draw.rect(self.screen, (90, 140, 210), thumb_rect, border_radius=4)

    def _scale_mouse_event(self, event: pygame.event.Event) -> pygame.event.Event:
        if self.display_scale == (1.0, 1.0) or not hasattr(event, "pos"):
            return event
        if event.type not in (pygame.MOUSEMOTION, pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
            return event
        scaled_dict = event.dict.copy()
        pos = scaled_dict.get("pos", event.pos)
        scaled_dict["pos"] = self._to_base_point(pos)
        if "rel" in scaled_dict:
            scaled_dict["rel"] = self._to_base_vector(scaled_dict["rel"])
        return pygame.event.Event(event.type, scaled_dict)

    def _resize_display(self, width: int, height: int):
        if self.fullscreen or not self.display_surface:
            return
        self._apply_windowed_mode((width, height))

    def _to_base_point(self, pos):
        sx, sy = self.display_scale
        if sx == 0 or sy == 0:
            return pos
        return (int(pos[0] / sx), int(pos[1] / sy))

    def _to_base_vector(self, vec):
        sx, sy = self.display_scale
        if sx == 0 or sy == 0:
            return vec
        return (int(vec[0] / sx), int(vec[1] / sy))

    def update(self, dt: float):
        self.profile.play_time_sec += dt
        
        # Aplicar multiplicador de produção dos trabalhadores
        worker_boost = self.worker_sys.get_production_boost()
        prestige_boost = self.prestige_sys.get_production_multiplier()
        boost_multiplier = self.boost_sys.get_production_multiplier()
        self.res_sys.set_production_multiplier(worker_boost * prestige_boost * boost_multiplier)
        
        self.event_sys.tick(dt)
        self.upg_sys.apply_upgrade_effects()
        self.res_sys.tick(dt)
        self.craft_sys.tick(dt)
        self.market_sys.tick(dt)
        self.quick_action_sys.tick(dt)
        self.research_sys.tick(dt)
        self.mission_sys.tick(dt)
        self.ach_sys.tick(dt)
        
        # Novos sistemas
        self.worker_sys.tick(dt)
        self.caravan_sys.tick(dt)
        self.dynamic_event_sys.tick(dt)
        
        # Sistemas de dificuldade
        self.tax_sys.tick(dt)
        self.maintenance_sys.tick(dt)
        self.disaster_sys.tick(dt)
        self.salary_sys.tick(dt)
        self.decay_sys.tick(dt)
        self.insurance_sys.tick(dt)
        self.loan_sys.tick(dt)
        self.boost_sys.tick(dt)
        
        # Sistemas de engajamento
        self.combo_sys.tick(dt)
        self.daily_challenge_sys.tick(dt)
        
        if time.time() - self.last_save_time > 60:
            save_game(
                SAVE_FILE,
                self.resources,
                self.sectors,
                self.upgrades,
                self.recipes,
                self.achievements,
                self.missions,
                self.profile,
            )
            self.last_save_time = time.time()
            logging.info("Auto-save executado")

    def draw(self):
        self.active_buttons = []
        # Fundo gradiente
        for i in range(WINDOW_H):
            shade = 25 + int((i / WINDOW_H) * 15)
            pygame.draw.line(self.screen, (shade, shade, shade + 5), (0, i), (WINDOW_W, i))
        
        self._draw_tab_bar()
        objective_rect = pygame.Rect(5, 40, WINDOW_W - 10, OBJECTIVE_BAR_HEIGHT)
        self.draw_objectives_bar(objective_rect)
        content_top = objective_rect.bottom + 5
        content_width = max(0, WINDOW_W - 10 - CONTENT_SCROLLBAR_WIDTH - 4)
        content_rect = pygame.Rect(
            5,
            content_top,
            content_width,
            WINDOW_H - content_top - NOTIFICATION_PANEL_HEIGHT - 10,
        )
        # Fundo do painel com borda arredondada
        pygame.draw.rect(self.screen, (40, 45, 52), content_rect, border_radius=8)
        pygame.draw.rect(self.screen, (80, 90, 105), content_rect, 2, border_radius=8)
        self.content_scroll_offset = max(0, min(self.content_scroll_offset, self.content_scroll_max))
        content_start_y = content_rect.y + 15 - self.content_scroll_offset
        final_y = self.draw_tab_content(content_rect)
        content_height = max(0, final_y - content_start_y)
        visible_height = max(0, content_rect.height - CONTENT_SCROLL_PADDING)
        self.content_scroll_max = max(0, content_height - visible_height)
        self._draw_content_scrollbar(content_rect, content_height, visible_height)
        notif_rect = pygame.Rect(
            5,
            WINDOW_H - NOTIFICATION_PANEL_HEIGHT - 5,
            WINDOW_W - 10,
            NOTIFICATION_PANEL_HEIGHT,
        )
        self.draw_notifications_panel(notif_rect)
        fps = self.clock.get_fps()
        font = pygame.font.SysFont("segoeui", 12)
        fps_surf = font.render(f"FPS: {fps:.0f}", True, (150, 150, 150))
        self.screen.blit(fps_surf, (WINDOW_W - 70, 5))
        
        # Indicador de combo (canto superior direito)
        combo_info = self.combo_sys.get_combo_info()
        if combo_info["is_active"] and combo_info["count"] >= 5:
            combo_x = WINDOW_W - 250
            combo_y = 45
            
            # Fundo do combo
            combo_bg = pygame.Rect(combo_x, combo_y, 240, 60)
            pygame.draw.rect(self.screen, (50, 20, 80, 200), combo_bg, border_radius=8)
            pygame.draw.rect(self.screen, (255, 100, 255), combo_bg, 3, border_radius=8)
            
            # Texto do combo
            combo_font_big = pygame.font.SysFont("segoeui", 28, bold=True)
            combo_font_small = pygame.font.SysFont("segoeui", 16)
            
            combo_text = f"🔥 COMBO x{combo_info['count']}"
            combo_surf = combo_font_big.render(combo_text, True, (255, 200, 100))
            self.screen.blit(combo_surf, (combo_x + 10, combo_y + 5))
            
            mult_text = f"Multiplicador: {combo_info['multiplier']}x"
            mult_surf = combo_font_small.render(mult_text, True, (255, 150, 255))
            self.screen.blit(mult_surf, (combo_x + 10, combo_y + 35))
            
            # Barra de tempo
            time_progress = combo_info["time_remaining"] / self.combo_sys.combo_window
            ProgressBar(pygame.Rect(combo_x + 10, combo_y + 52, 220, 5), time_progress, color=(255, 100, 255)).draw(self.screen)
        
        self.tooltip_mgr.draw(self.screen)
        self.draw_tutorial_overlay()
        self._present_frame()

    def draw_tab_content(self, area: pygame.Rect):
        x = area.x + 15
        initial_y = area.y + 15 - self.content_scroll_offset
        y = initial_y
        line_h = 28
        if self.active_tab == "Recursos":
            Label((x, y), "Recursos Disponíveis", font_size="large", color=(180, 200, 220)).draw(self.screen)
            y += 35
            y = self.draw_quick_actions(x, y) + 15
            
            # Exibir recursos em grid 2 colunas
            col_width = (area.width - 40) // 2
            col = 0
            start_x = x
            for key, res in self.resources.items():
                rate = self.get_resource_rate(key)
                icon = ICONS.get(key, "📦")
                amount_text = f"{res.amount:.1f}"
                rate_text = f"({rate:+.1f}/s)" if rate != 0 else ""
                Label((start_x, y), f"{amount_text} {rate_text}", icon=icon).draw(self.screen)
                
                col += 1
                if col >= 2:
                    col = 0
                    start_x = x
                    y += line_h
                else:
                    start_x = x + col_width
        elif self.active_tab == "Produção":
            Label((x, y), "Status de Produção", font_size="large", color=(180, 200, 220)).draw(self.screen)
            y += 35
            for sec_key, sector in self.sectors.items():
                if sector.active:
                    output = "+".join(
                        [
                            f"{self.resources[k].name}:{v * sector.output_multiplier:.1f}/s"
                            for k, v in sector.base_output.items()
                        ]
                    )
                    status = "Ativo"
                    status_color = (100, 220, 120)
                else:
                    output = "Produção parada (ative o setor)"
                    status = "Inativo"
                    status_color = (180, 100, 100)
                icon = ICONS.get(sec_key, "🏗️")
                Label((x, y), f"{sector.name} Nv{sector.level} [{status}]", icon=icon, color=status_color).draw(self.screen)
                y += line_h - 2
                Label((x + 30, y), f"→ {output}", color=(200, 200, 200)).draw(self.screen)
                y += line_h + 2
        elif self.active_tab == "Setores":
            Label((x, y), "Gerenciar Setores", font_size="large", color=(180, 200, 220)).draw(self.screen)
            y += 35
            for key, sector in self.sectors.items():
                icon = ICONS.get(key, "🏗️")
                if not sector.active:
                    costs = sector.activation_cost or {"Moedas": 0}
                    label = f"Ativar {sector.name} → {self.format_costs(costs)}"
                    callback = lambda sk=key: self.activate_sector(sk)
                    tooltip = "Ativa o setor e libera produção automática."
                else:
                    costs = {k: max(10.0, v * (1.5 ** sector.level)) for k, v in sector.base_output.items()}
                    label = f"Evoluir {sector.name} (Nv {sector.level}) → {self.format_costs(costs)}"
                    callback = lambda sk=key, c=costs: self.upgrade_sector(sk, c)
                    tooltip = "Melhora a produção do setor."
                btn = Button(pygame.Rect(x, y, 520, 30), label, callback, tooltip=tooltip, icon=icon)
                btn.enabled = self.can_afford(costs)
                btn.draw(self.screen)
                self.active_buttons.append(btn)
                y += 35
        elif self.active_tab == "Pesquisa":
            Label((x, y), "Árvore Tecnológica", font_size="large", color=(180, 200, 220)).draw(self.screen)
            y += 35
            for key, research in self.researches.items():
                if research.unlocked:
                    continue
                    
                icon = "🔬"
                can_research = self.research_sys.can_research(key)
                
                if research.researching:
                    status = "Pesquisando..."
                    progress = research.progress / research.time_sec
                    label = f"{research.name} ({int(progress * 100)}%)"
                    btn = Button(pygame.Rect(x, y, 520, 30), label, lambda: None, icon=icon)
                    btn.enabled = False
                else:
                    label = f"{research.name} → {self.format_costs(research.cost)}"
                    callback = lambda rk=key: self.start_research(rk)
                    tooltip = research.description
                    btn = Button(pygame.Rect(x, y, 520, 30), label, callback, tooltip=tooltip, icon=icon)
                    btn.enabled = can_research
                
                btn.draw(self.screen)
                self.active_buttons.append(btn)
                
                if research.researching:
                    progress_bar = ProgressBar(pygame.Rect(x, y + 32, 520, 8), progress, color=(100, 150, 255))
                    progress_bar.draw(self.screen)
                    y += 45
                else:
                    y += 35
            
            # Exibir pesquisas completas
            if any(r.unlocked for r in self.researches.values()):
                y += 15
                Label((x, y), "Tecnologias Desbloqueadas", font_size="med", color=(120, 200, 140)).draw(self.screen)
                y += 25
                for research in self.researches.values():
                    if research.unlocked:
                        Label((x, y), research.name, icon="✓", color=(140, 220, 160)).draw(self.screen)
                        y += 22
        
        elif self.active_tab == "Trabalhadores":
            Label((x, y), "Gerenciar Trabalhadores", font_size="large", color=(180, 200, 220)).draw(self.screen)
            y += 35
            
            # Contratar trabalhadores
            worker_types = [
                ("auto_clicker", "Auto-Clicker", "Clica automaticamente gerando recursos", "🖱️"),
                ("production_booster", "Impulsionador", "Aumenta produção de setores", "⚡"),
                ("cost_reducer", "Economista", "Reduz custos de upgrades", "💰"),
            ]
            
            for worker_id, name, desc, icon in worker_types:
                count = self.worker_sys.workers.get(worker_id, {}).get("count", 0)
                level = self.worker_sys.workers.get(worker_id, {}).get("level", 1)
                cost = self.worker_sys.get_worker_cost(worker_id)
                
                # Botão contratar
                btn_hire = Button(
                    pygame.Rect(x, y, 300, 26),
                    f"Contratar {name} ({count}) → {cost:.0f} Moedas",
                    lambda wid=worker_id: self.hire_worker(wid),
                    tooltip=desc,
                    icon=icon
                )
                btn_hire.enabled = self.resources["Moedas"].amount >= cost
                btn_hire.draw(self.screen)
                self.active_buttons.append(btn_hire)
                
                # Botão melhorar (só se tiver pelo menos 1)
                if count > 0:
                    upgrade_cost = self.worker_sys.get_upgrade_cost(worker_id)
                    btn_upgrade = Button(
                        pygame.Rect(x + 310, y, 240, 26),
                        f"Melhorar Nv{level} → {upgrade_cost:.0f} Moedas",
                        lambda wid=worker_id: self.upgrade_worker(wid),
                        tooltip=f"Melhora eficiência do {name}"
                    )
                    btn_upgrade.enabled = self.resources["Moedas"].amount >= upgrade_cost
                    btn_upgrade.draw(self.screen)
                    self.active_buttons.append(btn_upgrade)
                
                y += 32
            
            # Estatísticas dos trabalhadores
            y += 10
            Label((x, y), "Bônus Ativos:", font_size="med", color=(200, 200, 100)).draw(self.screen)
            y += 25
            Label((x, y), f"Auto-clicks: {self.worker_sys.workers.get('auto_clicker', {}).get('count', 0)} trabalhadores").draw(self.screen)
            y += 22
            prod_boost = self.worker_sys.get_production_boost()
            Label((x, y), f"Bônus produção: +{(prod_boost - 1.0) * 100:.0f}%").draw(self.screen)
            y += 22
            cost_reduction = self.worker_sys.get_cost_reduction()
            Label((x, y), f"Redução custos: -{(1.0 - cost_reduction) * 100:.0f}%").draw(self.screen)
        
        elif self.active_tab == "Caravanas":
            Label((x, y), "Comerciantes Viajantes", font_size="large", color=(180, 200, 220)).draw(self.screen)
            y += 35
            
            if self.caravan_sys.caravan_active:
                time_left = self.caravan_sys.get_time_remaining()
                Label((x, y), f"⏱️ Caravana partirá em: {time_left:.0f}s", color=(255, 220, 100)).draw(self.screen)
                y += 30
                
                Label((x, y), "Ofertas Disponíveis:", font_size="med").draw(self.screen)
                y += 25
                
                for idx, offer in enumerate(self.caravan_sys.current_caravan):
                    if offer.offer_type == "buy":
                        desc = f"Compram {offer.amount:.0f} {offer.resource_key} por {abs(list(offer.cost.values())[0]):.0f} Moedas"
                        icon = "💵"
                    elif offer.offer_type == "sell":
                        desc = f"Vendem {offer.amount:.0f} {offer.resource_key} por {list(offer.cost.values())[0]:.0f} Moedas ({offer.discount*100:.0f}% desc.)"
                        icon = "🛒"
                    else:  # trade
                        trade_res = list(offer.cost.keys())[0]
                        trade_amt = list(offer.cost.values())[0]
                        desc = f"Trocam {trade_amt:.0f} {trade_res} por {offer.amount:.0f} {offer.resource_key}"
                        icon = "🔄"
                    
                    btn = Button(
                        pygame.Rect(x, y, 600, 26),
                        desc,
                        lambda i=idx: self.accept_caravan_offer(i),
                        icon=icon
                    )
                    btn.draw(self.screen)
                    self.active_buttons.append(btn)
                    y += 32
            else:
                time_until = self.caravan_sys.get_time_until_next()
                Label((x, y), f"⏳ Próxima caravana em: {time_until:.0f}s", color=(150, 150, 150)).draw(self.screen)
                y += 25
                Label((x, y), "Aguarde a chegada dos comerciantes...", color=(180, 180, 180)).draw(self.screen)
        
        elif self.active_tab == "Prestígio":
            Label((x, y), "Sistema de Prestígio", font_size="large", color=(180, 200, 220)).draw(self.screen)
            y += 35
            
            # Calcular ganho de prestígio
            prestige_gain = self.prestige_sys.calculate_prestige_gain()
            Label((x, y), f"Você ganhará: {prestige_gain:.0f} Pontos de Prestígio", icon="⭐", color=(255, 215, 0)).draw(self.screen)
            y += 30
            
            Label((x, y), "O Prestígio reseta todos recursos e setores,", color=(255, 150, 150)).draw(self.screen)
            y += 22
            Label((x, y), "mas garante bônus permanentes!", color=(150, 255, 150)).draw(self.screen)
            y += 35
            
            # Botão de Prestígio
            btn_prestige = Button(
                pygame.Rect(x, y, 350, 32),
                f"🔄 RESETAR E GANHAR {prestige_gain:.0f} PRESTÍGIO",
                lambda: self.do_prestige(),
                tooltip="Reseta o jogo com bônus permanentes",
                icon="⭐"
            )
            btn_prestige.enabled = prestige_gain > 0
            btn_prestige.draw(self.screen)
            self.active_buttons.append(btn_prestige)
            y += 45
            
            # Loja de multiplicadores
            Label((x, y), "Multiplicadores Permanentes:", font_size="med", color=(200, 200, 100)).draw(self.screen)
            y += 30
            
            mult_types = [
                ("production", "Produção", "Aumenta produção de todos setores"),
                ("resource_gain", "Ganho de Recursos", "Aumenta recursos de ações"),
                ("prestige_gain", "Ganho de Prestígio", "Aumenta pontos futuros"),
            ]
            
            for mult_type, name, desc in mult_types:
                level = self.prestige_sys.multipliers.get(mult_type, 0)
                cost = self.prestige_sys.get_upgrade_cost(mult_type)
                current_bonus = level * 10  # 10% por nível
                
                btn = Button(
                    pygame.Rect(x, y, 550, 26),
                    f"{name} Nv{level} (+{current_bonus}%) → {cost} PP",
                    lambda mt=mult_type: self.buy_prestige_multiplier(mt),
                    tooltip=desc
                )
                btn.enabled = self.prestige_sys.prestige_points >= cost
                btn.draw(self.screen)
                self.active_buttons.append(btn)
                y += 32
            
            y += 10
            Label((x, y), f"💎 Pontos de Prestígio: {self.prestige_sys.prestige_points}", color=(255, 215, 0)).draw(self.screen)
        
        elif self.active_tab == "Finanças":
            Label((x, y), "Gerenciamento Financeiro", font_size="large", color=(180, 200, 220)).draw(self.screen)
            y += 35
            
            # Saldo atual
            saldo = self.resources["Moedas"].amount
            Label((x, y), f"💰 Saldo Atual: {saldo:.0f} Moedas", font_size="med", color=(255, 215, 0)).draw(self.screen)
            y += 35
            
            # Impostos
            Label((x, y), "💸 Sistema de Impostos", font_size="med", color=(255, 180, 180)).draw(self.screen)
            y += 25
            next_tax_time = self.tax_sys.get_time_until_next_tax()
            estimated_tax = self.tax_sys.get_estimated_next_tax()
            
            # Barra de progresso para impostos
            tax_progress = 1.0 - (next_tax_time / self.tax_sys.tax_interval)
            ProgressBar(pygame.Rect(x, y, 500, 15), tax_progress, color=(255, 100, 100)).draw(self.screen)
            y += 20
            
            Label((x, y), f"⏱️ Próxima cobrança em: {next_tax_time:.0f}s").draw(self.screen)
            y += 20
            Label((x, y), f"💵 Valor estimado: {estimated_tax:.0f} Moedas", color=(255, 200, 100)).draw(self.screen)
            y += 20
            Label((x, y), f"📊 Taxa: {self.tax_sys.tax_rate*100:.0f}% das Moedas + 50 por setor ativo", color=(200, 200, 200)).draw(self.screen)
            y += 20
            Label((x, y), f"💸 Última cobrança: {self.tax_sys.last_tax_amount:.0f} Moedas", color=(255, 150, 150)).draw(self.screen)
            y += 30
            
            # Manutenção
            Label((x, y), "🔧 Sistema de Manutenção", font_size="med", color=(255, 200, 100)).draw(self.screen)
            y += 25
            next_maint_time = self.maintenance_sys.get_time_until_next_maintenance()
            
            # Barra de progresso para manutenção
            maint_progress = 1.0 - (next_maint_time / self.maintenance_sys.maintenance_interval)
            ProgressBar(pygame.Rect(x, y, 500, 15), maint_progress, color=(255, 150, 50)).draw(self.screen)
            y += 20
            
            Label((x, y), f"⏱️ Próxima manutenção em: {next_maint_time:.0f}s").draw(self.screen)
            y += 22
            Label((x, y), "💰 Custos de manutenção por setor ativo:", color=(220, 220, 150)).draw(self.screen)
            y += 22
            
            total_maint_cost = 0
            for sector_key, sector in self.sectors.items():
                if sector.active:
                    costs = self.maintenance_sys.get_sector_maintenance_cost(sector_key)
                    cost_strs = [f"{v:.0f} {k}" for k, v in costs.items()]
                    cost_str = ", ".join(cost_strs)
                    
                    # Verificar se pode pagar
                    can_afford = all(self.resources.get(k).amount >= v for k, v in costs.items() if k in self.resources)
                    color = (100, 255, 100) if can_afford else (255, 100, 100)
                    
                    icon = ICONS.get(sector_key, "🏗️")
                    Label((x + 20, y), f"{cost_str}", icon=icon, color=color).draw(self.screen)
                    y += 22
                    
                    # Somar custo em moedas
                    if "Moedas" in costs:
                        total_maint_cost += costs["Moedas"]
            
            Label((x, y), f"📊 Custo total (Moedas): {total_maint_cost:.0f}", color=(255, 200, 100)).draw(self.screen)
            y += 25
            Label((x, y), "⚠️ Setor sem manutenção = desativa e perde 50% eficiência!", color=(255, 100, 100)).draw(self.screen)
            y += 30
            
            # Salários
            Label((x, y), "💰 Sistema de Salários", font_size="med", color=(150, 220, 255)).draw(self.screen)
            y += 25
            next_salary_time = self.salary_sys.get_time_until_next_salary()
            total_salary = self.salary_sys.calculate_total_salary()
            
            # Barra de progresso para salários
            salary_progress = 1.0 - (next_salary_time / self.salary_sys.salary_interval)
            ProgressBar(pygame.Rect(x, y, 500, 15), salary_progress, color=(100, 150, 255)).draw(self.screen)
            y += 20
            
            Label((x, y), f"⏱️ Próximo pagamento em: {next_salary_time:.0f}s").draw(self.screen)
            y += 22
            can_pay = saldo >= total_salary
            salary_color = (100, 255, 100) if can_pay else (255, 100, 100)
            Label((x, y), f"💵 Folha salarial: {total_salary:.0f} Moedas", color=salary_color).draw(self.screen)
            y += 22
            
            # Detalhamento por trabalhador
            for worker_id, data in self.worker_sys.workers.items():
                count = data.get("count", 0)
                level = data.get("level", 1)
                if count > 0:
                    base_salary = {"auto_clicker": 15, "production_booster": 25, "cost_reducer": 30}
                    salary = base_salary.get(worker_id, 20) * level * count
                    worker_names = {"auto_clicker": "Auto-Clickers", "production_booster": "Impulsionadores", "cost_reducer": "Economistas"}
                    Label((x + 20, y), f"{worker_names[worker_id]}: {count}x Nv{level} = {salary:.0f} Moedas").draw(self.screen)
                    y += 20
            
            y += 10
            Label((x, y), "⚠️ Sem dinheiro = trabalhadores menos eficientes!", color=(255, 100, 100)).draw(self.screen)
            y += 30
            
            # Deterioração
            Label((x, y), "⏳ Sistema de Deterioração", font_size="med", color=(200, 150, 255)).draw(self.screen)
            y += 25
            Label((x, y), "Recursos perecíveis se deterioram continuamente:", color=(220, 200, 255)).draw(self.screen)
            y += 22
            
            decay_info = self.decay_sys.get_decay_info()
            for res_key, loss_per_min in decay_info.items():
                if res_key in self.resources:
                    res_name = self.resources[res_key].name
                    current = self.resources[res_key].amount
                    icon = ICONS.get(res_key, "📦")
                    Label((x + 20, y), f"{res_name}: -{loss_per_min:.1f}/min (atual: {current:.0f})", icon=icon, color=(255, 200, 150)).draw(self.screen)
                    y += 22
            
            y += 30
            
            # Resumo financeiro
            Label((x, y), "📊 RESUMO FINANCEIRO", font_size="med", color=(255, 215, 0)).draw(self.screen)
            y += 25
            
            total_expenses = estimated_tax + total_maint_cost + total_salary
            Label((x, y), f"Gastos próximos: {total_expenses:.0f} Moedas", color=(255, 150, 150)).draw(self.screen)
            y += 22
            
            balance = saldo - total_expenses
            balance_color = (100, 255, 100) if balance >= 0 else (255, 100, 100)
            Label((x, y), f"Saldo após gastos: {balance:.0f} Moedas", color=balance_color).draw(self.screen)
        
        elif self.active_tab == "Seguros":
            Label((x, y), "🛡️ Sistema de Seguros", font_size="large", color=(180, 200, 220)).draw(self.screen)
            y += 35
            
            Label((x, y), "Proteja-se contra desastres devastadores!", color=(220, 220, 150)).draw(self.screen)
            y += 30
            
            # Seguros ativos
            if self.insurance_sys.has_active_insurance():
                Label((x, y), "✅ Seguros Ativos:", font_size="med", color=(100, 255, 100)).draw(self.screen)
                y += 25
                
                total_protection = self.insurance_sys.get_total_protection()
                Label((x, y), f"🛡️ Proteção Total: {total_protection*100:.0f}%", color=(150, 255, 150)).draw(self.screen)
                y += 22
                
                for ins_type, remaining in self.insurance_sys.get_active_insurances_info().items():
                    ins_info = self.insurance_sys.insurance_types[ins_type]
                    Label((x + 20, y), f"{ins_info['name']}: {remaining:.0f}s restantes", color=(200, 255, 200)).draw(self.screen)
                    y += 22
                
                y += 20
            else:
                Label((x, y), "⚠️ Nenhum seguro ativo - VULNERÁVEL A DESASTRES!", color=(255, 100, 100)).draw(self.screen)
                y += 30
            
            # Info sobre desastres
            next_disaster = self.disaster_sys.get_time_until_next_check()
            Label((x, y), f"💀 Próxima verificação de desastre: {next_disaster:.0f}s ({self.disaster_sys.disaster_chance*100:.0f}% chance)", color=(255, 150, 150)).draw(self.screen)
            y += 30
            
            # Contratar seguros
            Label((x, y), "Contratar Seguro:", font_size="med", color=(200, 200, 255)).draw(self.screen)
            y += 25
            
            for ins_key, ins_info in self.insurance_sys.insurance_types.items():
                name = ins_info["name"]
                cost = ins_info["cost"]
                duration = ins_info["duration"]
                protection = ins_info["protection"]
                desc = ins_info["description"]
                
                can_afford = self.resources["Moedas"].amount >= cost
                
                btn = Button(
                    pygame.Rect(x, y, 600, 28),
                    f"{name} - {cost} Moedas ({duration:.0f}s, {protection*100:.0f}% proteção)",
                    lambda ik=ins_key: self.buy_insurance(ik),
                    tooltip=desc,
                    icon="🛡️"
                )
                btn.enabled = can_afford
                btn.draw(self.screen)
                self.active_buttons.append(btn)
                y += 32
            
            y += 20
            Label((x, y), "💡 Dica: Seguro Total garante imunidade completa!", color=(150, 200, 255)).draw(self.screen)
        
        elif self.active_tab == "Empréstimos":
            Label((x, y), "💵 Sistema de Empréstimos", font_size="large", color=(180, 200, 220)).draw(self.screen)
            y += 35
            
            # Empréstimos ativos
            if self.loan_sys.active_loans:
                Label((x, y), "📋 Empréstimos Ativos:", font_size="med", color=(255, 200, 100)).draw(self.screen)
                y += 25
                
                total_debt = self.loan_sys.get_total_debt()
                Label((x, y), f"💳 Dívida Total: {total_debt:.0f} Moedas", color=(255, 150, 150)).draw(self.screen)
                y += 22
                
                next_payment, time_until = self.loan_sys.get_next_payment_info()
                can_pay_next = self.resources["Moedas"].amount >= next_payment
                payment_color = (100, 255, 100) if can_pay_next else (255, 100, 100)
                Label((x, y), f"⏱️ Próxima parcela em: {time_until:.0f}s = {next_payment:.0f} Moedas", color=payment_color).draw(self.screen)
                y += 25
                
                # Listar todos empréstimos
                for idx, loan in enumerate(self.loan_sys.active_loans):
                    time_left = loan.payment_interval - loan.payment_timer
                    Label((x + 20, y), f"Empréstimo #{idx+1}: {loan.remaining_payments}x de {loan.payment_amount:.0f} Moedas (próximo em {time_left:.0f}s)").draw(self.screen)
                    y += 22
                
                y += 20
                Label((x, y), "⚠️ ATENÇÃO: Não pagar = CALOTE (perde 20% de tudo)!", color=(255, 50, 50)).draw(self.screen)
                y += 30
            else:
                Label((x, y), "✅ Nenhum empréstimo ativo", color=(100, 255, 100)).draw(self.screen)
                y += 30
            
            # Limite de empréstimos
            Label((x, y), f"Empréstimos simultâneos: {len(self.loan_sys.active_loans)}/3", color=(200, 200, 200)).draw(self.screen)
            y += 30
            
            # Contratar empréstimos
            Label((x, y), "Solicitar Empréstimo:", font_size="med", color=(200, 255, 200)).draw(self.screen)
            y += 25
            
            for loan_key, loan_info in self.loan_sys.loan_options.items():
                name = loan_info["name"]
                amount = loan_info["amount"]
                interest = loan_info["interest_rate"]
                payments = loan_info["payments"]
                desc = loan_info["description"]
                
                total_with_interest = amount * (1 + interest)
                payment_amount = total_with_interest / payments
                
                can_take = len(self.loan_sys.active_loans) < 3
                
                btn = Button(
                    pygame.Rect(x, y, 700, 28),
                    f"{name}: {amount} Moedas (+{interest*100:.0f}% juros) = {payments}x de {payment_amount:.0f}",
                    lambda lk=loan_key: self.take_loan(lk),
                    tooltip=desc,
                    icon="💵"
                )
                btn.enabled = can_take
                btn.draw(self.screen)
                self.active_buttons.append(btn)
                y += 32
            
            y += 20
            Label((x, y), "💡 Dica: Use empréstimos para emergências, mas cuidado com os juros!", color=(150, 200, 255)).draw(self.screen)
        
        elif self.active_tab == "Boosts":
            Label((x, y), "⚡ Sistema de Boosts Temporários", font_size="large", color=(180, 200, 220)).draw(self.screen)
            y += 35
            
            Label((x, y), "Ative power-ups poderosos por tempo limitado!", color=(255, 220, 150)).draw(self.screen)
            y += 30
            
            # Boosts ativos
            if self.boost_sys.active_boosts:
                Label((x, y), "✨ Boosts Ativos:", font_size="med", color=(255, 200, 255)).draw(self.screen)
                y += 25
                
                for boost_name, boost_data in self.boost_sys.active_boosts.items():
                    boost_info = self.boost_sys.boost_types[boost_name]
                    emoji_map = {"producao_2x": "🚀", "producao_3x": "🚀🚀", "producao_5x": "🚀🚀🚀", "sem_custos": "💎", "sorte": "🍀"}
                    emoji = emoji_map.get(boost_name, "✨")
                    
                    # Barra de progresso
                    remaining = boost_data["remaining"]
                    progress = remaining / boost_info["duration"]
                    ProgressBar(pygame.Rect(x, y, 500, 15), progress, color=(255, 150, 255)).draw(self.screen)
                    y += 20
                    
                    Label((x, y), f"{emoji} {boost_info['name']}: {remaining:.0f}s restantes", color=(255, 200, 255)).draw(self.screen)
                    y += 25
                
                y += 15
            else:
                Label((x, y), "Nenhum boost ativo no momento", color=(200, 200, 200)).draw(self.screen)
                y += 30
            
            # Comprar boosts
            Label((x, y), "Ativar Boost:", font_size="med", color=(255, 220, 100)).draw(self.screen)
            y += 25
            
            boost_descriptions = {
                "producao_2x": "Dobra a velocidade de produção de TODOS os recursos",
                "producao_3x": "Triplica a velocidade de produção de TODOS os recursos",
                "producao_5x": "QUINTUPLICA a produção! Modo turbo absoluto!",
                "sem_custos": "Impostos, manutenção e salários ficam DE GRAÇA",
                "sorte": "Aumenta chances de eventos positivos e reduz negativos"
            }
            
            emoji_map = {"producao_2x": "🚀", "producao_3x": "🚀🚀", "producao_5x": "🚀🚀🚀", "sem_custos": "💎", "sorte": "🍀"}
            
            for boost_key in ["producao_2x", "producao_3x", "producao_5x", "sem_custos", "sorte"]:
                boost_info = self.boost_sys.boost_types[boost_key]
                name = boost_info["name"]
                cost = boost_info["cost"]
                duration = boost_info["duration"]
                desc = boost_descriptions[boost_key]
                emoji = emoji_map[boost_key]
                
                is_active = boost_key in self.boost_sys.active_boosts
                can_afford = self.resources["Moedas"].amount >= cost
                
                btn = Button(
                    pygame.Rect(x, y, 750, 28),
                    f"{emoji} {name} - {cost} Moedas ({duration:.0f}s)",
                    lambda bk=boost_key: self.buy_boost(bk),
                    tooltip=desc,
                    icon=emoji
                )
                btn.enabled = can_afford and not is_active
                btn.draw(self.screen)
                self.active_buttons.append(btn)
                y += 32
                
                # Mostrar descrição abaixo do botão
                Label((x + 20, y), desc, color=(180, 180, 180)).draw(self.screen)
                y += 24
            
            y += 10
            Label((x, y), "💡 DICA: Combine boosts para efeitos devastadores!", color=(255, 200, 100)).draw(self.screen)
            y += 22
            Label((x, y), "⚡ Use Boost 5x + Sem Custos = lucro máximo sem preocupações!", color=(150, 255, 150)).draw(self.screen)
        
        elif self.active_tab == "Desafios":
            Label((x, y), "🏆 Desafios Diários", font_size="large", color=(180, 200, 220)).draw(self.screen)
            y += 35
            
            # Tempo até reset
            time_until_reset = self.daily_challenge_sys.get_time_until_reset()
            hours = int(time_until_reset // 3600)
            minutes = int((time_until_reset % 3600) // 60)
            Label((x, y), f"🕐 Desafios resetam em: {hours}h {minutes}min", color=(255, 220, 100)).draw(self.screen)
            y += 25
            
            completed_today = self.daily_challenge_sys.get_completed_today()
            total_challenges = len(self.daily_challenge_sys.challenges)
            Label((x, y), f"✅ Completos hoje: {completed_today}/{total_challenges}", color=(150, 255, 150)).draw(self.screen)
            y += 35
            
            # Listar desafios
            for challenge_key, challenge in self.daily_challenge_sys.challenges.items():
                emoji = challenge["emoji"]
                name = challenge["name"]
                desc = challenge["description"]
                progress = challenge["progress"]
                target = challenge["target"]
                completed = challenge["completed"]
                reward = challenge["reward"]
                
                # Status do desafio
                if completed:
                    status_color = (100, 255, 100)
                    status_text = "✅ COMPLETO"
                else:
                    status_color = (255, 220, 150)
                    status_text = f"📊 {progress:.0f}/{target}"
                
                Label((x, y), f"{emoji} {name}", font_size="med", color=status_color).draw(self.screen)
                y += 22
                Label((x + 20, y), desc, color=(200, 200, 200)).draw(self.screen)
                y += 20
                
                # Barra de progresso
                progress_pct = min(1.0, progress / target)
                ProgressBar(pygame.Rect(x + 20, y, 600, 15), progress_pct, color=(100, 200, 255) if not completed else (100, 255, 100)).draw(self.screen)
                y += 20
                
                Label((x + 20, y), status_text, color=status_color).draw(self.screen)
                y += 18
                
                # Recompensa
                reward_text = ", ".join([f"{v} {k}" for k, v in reward.items()])
                Label((x + 20, y), f"🎁 Recompensa: {reward_text}", color=(255, 215, 0)).draw(self.screen)
                y += 30
            
            y += 10
            Label((x, y), "💡 Complete todos os desafios para ganhar recompensas massivas!", color=(150, 200, 255)).draw(self.screen)
        
        elif self.active_tab == "Mercado":
            Label((x, y), "🏪 Mercado de Recursos", font_size="large", color=(180, 200, 220)).draw(self.screen)
            y += 35
            
            Label((x, y), "💹 Preços em tempo real (ajustados por IA de oferta/demanda)", font_size="med", color=(150, 200, 255)).draw(self.screen)
            y += 30
            
            col_offset = 0
            for mode in ["Comprar", "Vender"]:
                y_col = y
                Label((x + col_offset, y_col), mode, font_size="med", color=(200, 200, 100)).draw(self.screen)
                y_col += 25
                
                for key, res in self.resources.items():
                    if key == "Moedas":
                        continue
                    
                    price = self.market_sys.prices.get(key, 0.0)
                    stock = res.amount
                    
                    if mode == "Comprar":
                        rect = pygame.Rect(x + col_offset, y_col, 220, 22)
                        cost = price * 25
                        btn = Button(
                            rect,
                            f"Comprar 25 {res.name}",
                            lambda rk=key: self.buy_resource(rk, 25),
                            tooltip=f"Custo: {cost:.0f} Moedas"
                        )
                        btn.enabled = self.resources["Moedas"].amount >= cost
                        btn.draw(self.screen)
                        self.active_buttons.append(btn)
                        
                        Label((rect.right + 5, y_col + 4), f"{price:.1f} M/un").draw(self.screen)
                    else:
                        # Botão Vender 25
                        rect = pygame.Rect(x + col_offset, y_col, 150, 22)
                        sell_value = price * 25 * 0.9
                        btn = Button(
                            rect,
                            f"Vender 25",
                            lambda rk=key: self.sell_resource(rk, 25),
                            tooltip=f"Recebe: {sell_value:.0f} Moedas"
                        )
                        btn.enabled = stock >= 25
                        btn.draw(self.screen)
                        self.active_buttons.append(btn)
                        
                        # Botão Vender Tudo
                        rect_all = pygame.Rect(x + col_offset + 155, y_col, 100, 22)
                        total_value = price * stock * 0.9
                        btn_all = Button(
                            rect_all,
                            f"Tudo ({stock:.0f})",
                            lambda rk=key: self.sell_all_resource(rk),
                            tooltip=f"Vender tudo por {total_value:.0f} Moedas",
                            icon="💰"
                        )
                        btn_all.enabled = stock > 0
                        btn_all.draw(self.screen)
                        self.active_buttons.append(btn_all)
                        
                        Label((rect.right + 110, y_col + 4), f"{price:.1f} M/un").draw(self.screen)
                    
                    y_col += 26
                
                col_offset += 380
        
        elif self.active_tab == "Oficina":
            for recipe in self.recipes.values():
                if recipe.active:
                    status = "Em andamento"
                    progress = recipe.progress / recipe.time_sec
                else:
                    status = "Pronto" if recipe.progress == 0 else "Aguardando"
                    progress = 0.0
                btn = Button(
                    pygame.Rect(x, y, 280, 22),
                    f"Forjar {recipe.key} ({status})",
                    lambda rk=recipe.key: self.start_craft_action(rk),
                    tooltip="Gasta recursos para criar itens valiosos.",
                )
                btn.enabled = (not recipe.active) and self.can_afford(recipe.inputs)
                btn.draw(self.screen)
                self.active_buttons.append(btn)
                ProgressBar(pygame.Rect(x + 290, y, 200, 22), progress).draw(self.screen)
                Label((x + 510, y + 4), f"Custo: {self.format_costs(recipe.inputs)}").draw(self.screen)
                y += line_h
        elif self.active_tab == "Estatísticas":
            Label((x, y), f"Tempo de jogo: {self.profile.play_time_sec / 60:.1f} min").draw(self.screen)
            y += line_h
            Label((x, y), f"Prestígio: {self.profile.prestige_count}").draw(self.screen)
            y += line_h
            for achievement in self.achievements.values():
                color = (120, 200, 120) if achievement.unlocked else (200, 200, 200)
                Label(
                    (x, y),
                    f"{achievement.name} -> {'Concluída' if achievement.unlocked else 'Pendente'}",
                    color=color,
                ).draw(self.screen)
                y += line_h
        elif self.active_tab == "Missões":
            for mission in self.missions.values():
                color = (120, 200, 120) if mission.completed else (230, 200, 120)
                Label(
                    (x, y),
                    f"{mission.description} => {'OK' if mission.completed else 'Pendente'}",
                    color=color,
                ).draw(self.screen)
                y += line_h
        elif self.active_tab == "Perfil":
            Label((x, y), f"Cliques: {self.profile.total_clicks}").draw(self.screen)
            y += line_h
            Label((x, y), f"Prestígios: {self.profile.prestige_count}").draw(self.screen)
            y += line_h
            Label((x, y), f"Moedas atuais: {self.resources['Moedas'].amount:.1f}").draw(self.screen)
        elif self.active_tab == "Configurações":
            btn_save = Button(
                pygame.Rect(x, y, 220, 24),
                "Salvar Agora (S)",
                lambda: save_game(
                    SAVE_FILE,
                    self.resources,
                    self.sectors,
                    self.upgrades,
                    self.recipes,
                    self.achievements,
                    self.missions,
                    self.profile,
                ),
                tooltip="Força salvamento imediato.",
            )
            btn_save.draw(self.screen)
            self.active_buttons.append(btn_save)
            y += line_h
            
            # Botão de tela cheia
            btn_fullscreen = Button(
                pygame.Rect(x, y, 320, 24),
                f"{'🪟 Voltar para Janela (F11)' if self.fullscreen else '🖥️ Tela Cheia (F11)'}",
                self.toggle_fullscreen,
                tooltip="Alterna entre modo janela e tela cheia escalada sem bordas pretas.",
            )
            btn_fullscreen.draw(self.screen)
            self.active_buttons.append(btn_fullscreen)
            y += line_h
            
            Label((x, y), "ESC: sair | H: ocultar tutorial | F1: reiniciar tutorial | F11: tela cheia").draw(self.screen)
        elif self.active_tab == "Ajuda":
            dicas = [
                "1. Use Ações Rápidas para obter recursos iniciais.",
                "2. Abra Setores, ative e evolua os prédios.",
                "3. Veja Produção para acompanhar ganhos por segundo.",
                "4. Use a Oficina para forjar artefatos valiosos.",
                "5. No Mercado compre ou venda conforme necessidade.",
                "6. Confira Missões e conquistas para metas diárias.",
                "7. Painel inferior mostra notificações importantes.",
                "8. Pressione F1 para reiniciar o tutorial a qualquer momento.",
                "9. Pressione F11 para alternar entre janela e tela cheia sem bordas.",
            ]
            for dica in dicas:
                Label((x, y), dica).draw(self.screen)
                y += line_h

        return y

    def activate_sector(self, sector_key: str):
        self.combo_sys.register_action()  # Registrar ação para combo
        sector = self.sectors[sector_key]
        if sector.active:
            self.push_notification(f"{sector.name} já está ativo.")
            return
        costs = sector.activation_cost or {"Moedas": 0}
        if not self.can_afford(costs):
            self.push_notification("Recursos insuficientes para ativar este setor.")
            return
        for key, value in costs.items():
            if key in self.resources:
                self.resources[key].amount -= value
        sector.active = True
        self.profile.total_clicks += 1
        self.daily_challenge_sys.update_progress("gestor", 1)  # Progresso no desafio
        self.push_notification(f"{sector.name} foi ativado!")
        self.tutorial_sys.notify("sector_activate")

    def upgrade_sector(self, sector_key: str, costs: Dict[str, float]):
        self.combo_sys.register_action()  # Registrar ação para combo
        sector = self.sectors[sector_key]
        if not sector.active:
            self.push_notification("Ative o setor antes de evoluir.")
            return
        if not self.can_afford(costs):
            self.push_notification("Recursos insuficientes para evoluir.")
            return
        for key, value in costs.items():
            self.resources[key].amount -= value
        sector.level += 1
        for res_key, base in sector.base_output.items():
            sector.base_output[res_key] = base * 1.15
        self.profile.total_clicks += 1
        self.push_notification(f"{sector.name} atingiu o nível {sector.level}!")
        self.tutorial_sys.notify("sector_upgrade")

    def format_costs(self, costs: Dict[str, float]) -> str:
        if not costs:
            return "Sem custo"
        parts = []
        for key, value in costs.items():
            res = self.resources.get(key)
            name = res.name if res else key
            parts.append(f"{name}:{value:.0f}")
        return ", ".join(parts)

    def draw_quick_actions(self, x: int, y: int) -> int:
        Label((x, y), "Ações rápidas").draw(self.screen)
        y += 24
        for action in self.quick_actions.values():
            rewards_text = ", ".join(
                [f"{self.resources[r].name}+{amt:.0f}" for r, amt in action.rewards.items()]
            )
            rect = pygame.Rect(x, y, 280, 24)
            btn = Button(
                rect,
                f"{action.label} ({rewards_text})",
                lambda key=action.key: self.use_quick_action(key),
                tooltip=action.description,
            )
            btn.enabled = action.remaining <= 0
            btn.draw(self.screen)
            self.active_buttons.append(btn)
            cooldown = "Pronto" if action.remaining <= 0 else f"{action.remaining:.1f}s"
            Label((rect.right + 10, y + 4), f"Recarga: {cooldown}").draw(self.screen)
            if action.cooldown > 0:
                progress = 1 - (action.remaining / action.cooldown)
            else:
                progress = 1.0
            ProgressBar(pygame.Rect(x, y + 26, 280, 6), progress, color=(200, 170, 80)).draw(self.screen)
            y += 36
        return y

    def draw_objectives_bar(self, rect: pygame.Rect):
        pygame.draw.rect(self.screen, (40, 45, 70), rect)
        pygame.draw.rect(self.screen, (120, 120, 150), rect, 1)
        
        # Info básica
        missions_pending = [m.description for m in self.missions.values() if not m.completed]
        mission_text = " | ".join(missions_pending[:2]) if missions_pending else "Todas as missões concluídas"
        evolucoes = self.count_affordable_upgrades()
        quick_ready = sum(1 for act in self.quick_actions.values() if act.remaining <= 0)
        
        # Info de eventos dinâmicos
        event_text = ""
        if self.dynamic_event_sys.active_event:
            time_left = self.dynamic_event_sys.get_time_remaining()
            event_text = f" | 🎲 {self.dynamic_event_sys.active_event.title} ({time_left:.0f}s)"
        
        Label(
            (rect.x + 10, rect.y + 6),
            f"Missões: {mission_text} | Evoluções: {evolucoes} | Ações: {quick_ready}{event_text}",
        ).draw(self.screen)

    def draw_notifications_panel(self, rect: pygame.Rect):
        pygame.draw.rect(self.screen, (30, 30, 45), rect)
        pygame.draw.rect(self.screen, (100, 100, 120), rect, 1)
        Label((rect.x + 10, rect.y + 6), "Notificações recentes").draw(self.screen)
        recent = self.notifications[-self.notification_limit :]
        y = rect.y + 24
        for entry in reversed(recent):
            ts = time.strftime("%H:%M:%S", time.localtime(entry.timestamp))
            Label((rect.x + 10, y), f"[{ts}] {entry.text}").draw(self.screen)
            y += 14

    def draw_tutorial_overlay(self):
        step = self.tutorial_sys.current_step()
        if not step:
            return
        overlay = pygame.Surface((WINDOW_W, WINDOW_H), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 140))
        self.screen.blit(overlay, (0, 0))
        box = pygame.Rect(120, 140, WINDOW_W - 240, 160)
        pygame.draw.rect(self.screen, (245, 245, 230), box)
        pygame.draw.rect(self.screen, (80, 80, 80), box, 2)
        Label((box.x + 10, box.y + 10), "Tutorial").draw(self.screen)
        Label((box.x + 10, box.y + 40), step.message, color=(30, 30, 30)).draw(self.screen)
        Label((box.x + 10, box.y + 70), step.hint, color=(60, 60, 60)).draw(self.screen)
        Label((box.x + 10, box.y + 110), "Pressione H para ocultar ou F1 para reiniciar.", color=(80, 80, 80)).draw(
            self.screen
        )

    def get_resource_rate(self, res_key: str) -> float:
        total = 0.0
        for sector in self.sectors.values():
            if not sector.active:
                continue
            total += sector.base_output.get(res_key, 0.0) * sector.output_multiplier
        return total

    def count_affordable_upgrades(self) -> int:
        total = 0
        for sector in self.sectors.values():
            if not sector.active:
                continue
            costs = {k: max(10.0, v * (1.5 ** sector.level)) for k, v in sector.base_output.items()}
            if self.can_afford(costs):
                total += 1
        return total

    def can_afford(self, costs: Dict[str, float]) -> bool:
        return all(self.resources.get(key) and self.resources[key].amount >= value for key, value in costs.items())

    def use_quick_action(self, key: str):
        action = self.quick_actions[key]
        if not self.quick_action_sys.trigger(key):
            self.push_notification(f"{action.label} ainda recarregando ({action.remaining:.1f}s).")

    def buy_resource(self, res: str, amount: float):
        self.combo_sys.register_action()  # Registrar combo
        resource = self.resources[res]
        if self.market_sys.buy(res, amount):
            self.profile.total_clicks += 1
            self.daily_challenge_sys.update_progress("comerciante", 1)  # Progresso no desafio
            price = self.market_sys.prices.get(res, 0.0) * amount
            self.push_notification(f"Compra de {amount} {resource.name} por {price:.1f} Moedas.")
        else:
            self.push_notification("Moedas insuficientes para comprar.")

    def sell_resource(self, res: str, amount: float):
        self.combo_sys.register_action()  # Registrar combo
        resource = self.resources[res]
        if self.market_sys.sell(res, amount):
            self.profile.total_clicks += 1
            self.daily_challenge_sys.update_progress("comerciante", 1)  # Progresso no desafio
            revenue = self.market_sys.prices.get(res, 0.0) * amount * 0.9
            self.push_notification(f"Venda de {amount} {resource.name} rendeu {revenue:.1f} Moedas.")
        else:
            self.push_notification("Recursos insuficientes para vender.")
    
    def sell_all_resource(self, res: str):
        """Vende todo o estoque de um recurso."""
        self.combo_sys.register_action()  # Registrar combo
        resource = self.resources[res]
        success, value = self.market_sys.sell_all(res)
        if success:
            self.profile.total_clicks += 1
            self.daily_challenge_sys.update_progress("comerciante", 1)
            self.push_notification(f"💰 Vendeu TUDO de {resource.name} por {value:.1f} Moedas!")
        else:
            self.push_notification(f"Nenhum {resource.name} para vender.")

    def start_craft_action(self, recipe_key: str):
        self.combo_sys.register_action()  # Registrar combo
        if self.craft_sys.start(recipe_key):
            self.profile.total_clicks += 1
            self.push_notification(f"Forja de {recipe_key} iniciada.")
            self.tutorial_sys.notify("craft_start")
        else:
            self.push_notification("Recursos insuficientes ou oficina ocupada.")

    def on_quick_action_triggered(self, action: QuickAction):
        self.combo_sys.register_action()  # Registrar combo
        rewards = ", ".join([f"{self.resources[k].name}+{v:.0f}" for k, v in action.rewards.items()])
        self.push_notification(f"{action.label} executada: {rewards}!")
        self.tutorial_sys.notify("quick_action")

    def on_mission_complete(self, mission: Mission):
        self.push_notification(f"Missão concluída: {mission.description}")
        self.tutorial_sys.notify("mission_complete")
    
    def start_research(self, research_key: str):
        if self.research_sys.start_research(research_key):
            research = self.researches[research_key]
            self.profile.total_clicks += 1
            self.push_notification(f"Pesquisa iniciada: {research.name}")
        else:
            self.push_notification("Não é possível iniciar esta pesquisa agora.")
    
    def hire_worker(self, worker_id: str):
        """Contrata um trabalhador."""
        cost = self.worker_sys.get_worker_cost(worker_id)
        if self.resources["Moedas"].amount >= cost:
            self.resources["Moedas"].amount -= cost
            self.worker_sys.hire_worker(worker_id)
            self.profile.total_clicks += 1
            self.push_notification(f"Trabalhador contratado: {worker_id}")
        else:
            self.push_notification("Moedas insuficientes!")
    
    def upgrade_worker(self, worker_id: str):
        """Melhora um trabalhador."""
        cost = self.worker_sys.get_upgrade_cost(worker_id)
        if self.resources["Moedas"].amount >= cost:
            self.resources["Moedas"].amount -= cost
            self.worker_sys.upgrade_worker(worker_id)
            self.profile.total_clicks += 1
            self.push_notification(f"Trabalhador melhorado: {worker_id}")
        else:
            self.push_notification("Moedas insuficientes!")
    
    def accept_caravan_offer(self, offer_index: int):
        """Aceita uma oferta da caravana."""
        if self.caravan_sys.accept_offer(offer_index):
            self.profile.total_clicks += 1
            self.push_notification("Negócio fechado com a caravana!")
        else:
            self.push_notification("Não foi possível aceitar esta oferta.")
    
    def do_prestige(self):
        """Executa o prestígio (reset com bônus)."""
        prestige_gain = self.prestige_sys.calculate_prestige_gain()
        if prestige_gain > 0:
            self.prestige_sys.do_prestige()
            self.profile.prestige_count += 1
            self.profile.total_clicks += 1
            self.push_notification(f"⭐ PRESTÍGIO! +{prestige_gain:.0f} Pontos de Prestígio!")
        else:
            self.push_notification("Você precisa ter mais recursos para fazer Prestígio.")
    
    def buy_prestige_multiplier(self, mult_type: str):
        """Compra um multiplicador permanente."""
        if self.prestige_sys.buy_multiplier(mult_type):
            self.profile.total_clicks += 1
            self.push_notification(f"Multiplicador melhorado: {mult_type}")
        else:
            self.push_notification("Pontos de Prestígio insuficientes!")
    
    def buy_insurance(self, ins_type: str):
        """Compra um seguro."""
        if self.insurance_sys.buy_insurance(ins_type):
            self.profile.total_clicks += 1
        else:
            self.push_notification("Moedas insuficientes para seguro!")
    
    def take_loan(self, loan_type: str):
        """Pega um empréstimo."""
        if self.loan_sys.take_loan(loan_type):
            self.profile.total_clicks += 1
        else:
            self.push_notification("Não foi possível pegar empréstimo (limite: 3)")
    
    def on_research_complete(self, research: Research):
        self.push_notification(f"Pesquisa concluída: {research.name}!")
    
    def on_worker_auto_click(self, worker_name: str, resource_key: str, amount: float):
        """Callback quando trabalhador realiza auto-click."""
        if resource_key in self.resources:
            self.resources[resource_key].amount += amount
    
    def on_caravan_arrival(self):
        """Callback quando caravana chega."""
        self.push_notification("🎪 Caravana chegou! Confira as ofertas na aba Caravanas!")
    
    def on_dynamic_event(self, event):
        """Callback quando evento dinâmico ocorre."""
        self.push_notification(f"⚠️ {event.title}")
    
    def on_tax_collected(self, amount: float):
        """Callback quando imposto é cobrado."""
        self.push_notification(f"💸 Impostos pagos: {amount:.0f} Moedas")
    
    def on_maintenance_failed(self, sector_name: str):
        """Callback quando manutenção falha."""
        self.push_notification(f"⚠️ {sector_name} desativado por falta de manutenção!")
    
    def on_disaster(self, disaster):
        """Callback quando desastre ocorre."""
        self.push_notification(f"💀 DESASTRE! {disaster['name']}")
        self.push_notification(f"    {disaster['description']}")
    
    def on_salary_paid(self, amount: float):
        """Callback quando salários são pagos."""
        self.push_notification(f"💰 Salários pagos: {amount:.0f} Moedas")
    
    def on_salary_failed(self):
        """Callback quando não consegue pagar salários."""
        self.push_notification(f"⚠️ Sem dinheiro para salários! Trabalhadores menos eficientes.")
    
    def on_decay(self, res_key: str, amount: float):
        """Callback quando recurso se deteriora."""
        res_name = self.resources[res_key].name
        self.push_notification(f"⏳ {res_name} deteriorou: -{amount:.1f}")
    
    def on_insurance_bought(self, ins_type: str):
        """Callback quando seguro é comprado."""
        self.push_notification(f"🛡️ Seguro contratado: {self.insurance_sys.insurance_types[ins_type]['name']}")
    
    def on_loan_taken(self, amount: float):
        """Callback quando empréstimo é feito."""
        self.push_notification(f"💵 Empréstimo recebido: {amount:.0f} Moedas")
    
    def on_payment_made(self, amount: float):
        """Callback quando parcela é paga."""
        self.push_notification(f"💳 Parcela paga: {amount:.0f} Moedas")
    
    def on_loan_defaulted(self):
        """Callback quando não paga empréstimo."""
        self.push_notification(f"💀 CALOTE! Perdeu 20% de todos recursos como penalidade!")
    
    def on_boost_activated(self, boost_name: str):
        """Callback quando ativa um boost."""
        boost_info = {
            "producao_2x": "🚀 BOOST 2X! Produção dobrada por 30s!",
            "producao_3x": "🚀🚀 BOOST 3X! Produção triplicada por 60s!",
            "producao_5x": "🚀🚀🚀 SUPER BOOST 5X! Produção quintuplicada por 90s!",
            "sem_custos": "💎 CUSTO ZERO! Impostos e manutenção grátis por 60s!",
            "sorte": "🍀 SORTE! Chance de eventos positivos por 45s!"
        }
        msg = boost_info.get(boost_name, f"✨ Boost {boost_name} ativado!")
        self.push_notification(msg)
    
    def buy_boost(self, boost_name: str):
        """Compra um boost."""
        self.combo_sys.register_action()  # Registrar ação para combo
        success, msg = self.boost_sys.buy_boost(boost_name)
        self.push_notification(msg)
    
    def on_combo_level_up(self, level: int, multiplier: float):
        """Callback quando alcança novo nível de combo."""
        self.push_notification(f"🔥 COMBO x{level}! Multiplicador: {multiplier}x!")
    
    def on_challenge_complete(self, challenge_name: str, reward: Dict):
        """Callback quando completa desafio diário."""
        reward_text = ", ".join([f"{v} {k}" for k, v in reward.items()])
        self.push_notification(f"🏆 DESAFIO COMPLETO: {challenge_name}! Ganhou: {reward_text}")

    def push_notification(self, text: str):
        self.notifications.append(NotificationEntry(text=text, timestamp=time.time()))
        if len(self.notifications) > self.notification_limit:
            self.notifications = self.notifications[-self.notification_limit :]


if __name__ == '__main__':
    Game().run()
