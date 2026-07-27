"""
config.py – Constantes globales de configuración para el laberinto.
"""

from dataclasses import dataclass, field


# ---------------------------------------------------------------------------
# Tamaños de laberinto disponibles (filas, columnas)
# ---------------------------------------------------------------------------
MAZE_SIZES = {
    'S': (15, 15),
    'M': (25, 25),
    'L': (35, 35),
    'XL': (50, 50),
}
SIZE_LABELS = list(MAZE_SIZES.keys())

# Ventana
WINDOW_WIDTH = 800
SIDE_PANEL_WIDTH = 220
WINDOW_TOTAL_WIDTH = WINDOW_WIDTH + SIDE_PANEL_WIDTH
WINDOW_HEIGHT = WINDOW_WIDTH

# ---------------------------------------------------------------------------
# Sistema de temas
# ---------------------------------------------------------------------------

@dataclass
class Theme:
    name: str
    bg_maze: tuple
    bg_panel: tuple
    bg_panel_section: tuple
    bg_card: tuple
    wall_color: tuple
    border_color: tuple
    wall_shadow_dark: tuple
    wall_shadow_light: tuple
    cell_bevel_dark: tuple
    cell_bevel_light: tuple
    color_unexplored: tuple
    color_gen_current: tuple
    color_explored_base: tuple
    color_explored_recent: tuple
    color_frontier: tuple
    color_current: tuple
    color_path: tuple
    color_start: tuple
    color_goal: tuple
    text_primary: tuple
    text_secondary: tuple
    text_accent: tuple
    text_success: tuple
    text_warning: tuple
    text_muted: tuple
    algo_colors: dict = field(default_factory=lambda: {
        'bfs':   (100, 180, 255),
        'astar': (255, 140, 80),
        'dfs':   (180, 100, 255),
        None:    (130, 130, 170),
    })


NEON_DARK = Theme(
    name='Neon Dark',
    bg_maze=(10, 10, 18),
    bg_panel=(14, 14, 24),
    bg_panel_section=(22, 22, 38),
    bg_card=(18, 18, 32),
    wall_color=(180, 180, 220),
    border_color=(60, 60, 100),
    wall_shadow_dark=(40, 40, 70),
    wall_shadow_light=(200, 200, 240),
    cell_bevel_dark=(8, 8, 14),
    cell_bevel_light=(18, 18, 30),
    color_unexplored=(10, 10, 18),
    color_gen_current=(255, 200, 60),
    color_explored_base=(30, 80, 160),
    color_explored_recent=(80, 180, 255),
    color_frontier=(255, 160, 40),
    color_current=(255, 255, 255),
    color_path=(50, 255, 140),
    color_start=(0, 210, 100),
    color_goal=(255, 70, 100),
    text_primary=(220, 220, 240),
    text_secondary=(130, 130, 170),
    text_accent=(100, 210, 255),
    text_success=(50, 255, 140),
    text_warning=(255, 200, 60),
    text_muted=(80, 80, 110),
)

FOREST = Theme(
    name='Forest',
    bg_maze=(12, 20, 12),
    bg_panel=(16, 26, 16),
    bg_panel_section=(22, 36, 22),
    bg_card=(20, 32, 20),
    wall_color=(140, 180, 120),
    border_color=(50, 80, 40),
    wall_shadow_dark=(30, 50, 25),
    wall_shadow_light=(160, 200, 140),
    cell_bevel_dark=(10, 16, 10),
    cell_bevel_light=(18, 30, 18),
    color_unexplored=(12, 20, 12),
    color_gen_current=(200, 220, 100),
    color_explored_base=(30, 100, 50),
    color_explored_recent=(80, 220, 100),
    color_frontier=(220, 180, 60),
    color_current=(240, 255, 220),
    color_path=(100, 255, 120),
    color_start=(60, 200, 80),
    color_goal=(255, 120, 80),
    text_primary=(210, 230, 200),
    text_secondary=(130, 160, 120),
    text_accent=(120, 230, 140),
    text_success=(100, 255, 120),
    text_warning=(220, 200, 80),
    text_muted=(80, 110, 70),
    algo_colors={
        'bfs':   (100, 200, 120),
        'astar': (220, 180, 80),
        'dfs':   (160, 120, 220),
        None:    (130, 160, 120),
    },
)

OCEAN = Theme(
    name='Ocean',
    bg_maze=(8, 16, 28),
    bg_panel=(10, 20, 34),
    bg_panel_section=(16, 30, 48),
    bg_card=(14, 26, 42),
    wall_color=(140, 200, 240),
    border_color=(40, 80, 120),
    wall_shadow_dark=(20, 50, 80),
    wall_shadow_light=(160, 220, 255),
    cell_bevel_dark=(6, 12, 22),
    cell_bevel_light=(14, 28, 46),
    color_unexplored=(8, 16, 28),
    color_gen_current=(120, 220, 255),
    color_explored_base=(20, 80, 140),
    color_explored_recent=(60, 200, 255),
    color_frontier=(0, 180, 200),
    color_current=(200, 240, 255),
    color_path=(60, 255, 220),
    color_start=(0, 220, 180),
    color_goal=(255, 120, 160),
    text_primary=(200, 230, 250),
    text_secondary=(120, 170, 200),
    text_accent=(100, 220, 255),
    text_success=(60, 255, 180),
    text_warning=(255, 220, 100),
    text_muted=(70, 110, 140),
    algo_colors={
        'bfs':   (60, 180, 255),
        'astar': (255, 180, 80),
        'dfs':   (200, 120, 255),
        None:    (120, 170, 200),
    },
)

SUNSET = Theme(
    name='Sunset',
    bg_maze=(24, 12, 22),
    bg_panel=(30, 16, 28),
    bg_panel_section=(44, 24, 40),
    bg_card=(38, 20, 34),
    wall_color=(240, 180, 200),
    border_color=(100, 50, 80),
    wall_shadow_dark=(70, 30, 55),
    wall_shadow_light=(255, 200, 220),
    cell_bevel_dark=(18, 8, 16),
    cell_bevel_light=(32, 16, 28),
    color_unexplored=(24, 12, 22),
    color_gen_current=(255, 200, 80),
    color_explored_base=(140, 40, 100),
    color_explored_recent=(255, 120, 180),
    color_frontier=(255, 160, 60),
    color_current=(255, 230, 240),
    color_path=(255, 200, 80),
    color_start=(80, 255, 160),
    color_goal=(255, 80, 120),
    text_primary=(240, 220, 230),
    text_secondary=(180, 130, 160),
    text_accent=(255, 180, 220),
    text_success=(80, 255, 160),
    text_warning=(255, 220, 80),
    text_muted=(120, 80, 100),
    algo_colors={
        'bfs':   (100, 200, 255),
        'astar': (255, 160, 80),
        'dfs':   (220, 140, 255),
        None:    (180, 130, 160),
    },
)

MIDNIGHT = Theme(
    name='Midnight',
    bg_maze=(6, 4, 18),
    bg_panel=(8, 6, 22),
    bg_panel_section=(14, 10, 36),
    bg_card=(12, 8, 30),
    wall_color=(120, 90, 220),
    border_color=(55, 35, 110),
    wall_shadow_dark=(25, 15, 65),
    wall_shadow_light=(160, 130, 255),
    cell_bevel_dark=(4, 3, 14),
    cell_bevel_light=(12, 8, 28),
    color_unexplored=(6, 4, 18),
    color_gen_current=(220, 80, 255),
    color_explored_base=(50, 20, 130),
    color_explored_recent=(130, 60, 255),
    color_frontier=(255, 80, 180),
    color_current=(240, 200, 255),
    color_path=(160, 255, 220),
    color_start=(60, 230, 200),
    color_goal=(255, 50, 130),
    text_primary=(225, 215, 245),
    text_secondary=(145, 120, 190),
    text_accent=(190, 140, 255),
    text_success=(60, 230, 200),
    text_warning=(255, 210, 80),
    text_muted=(80, 65, 120),
    algo_colors={
        'bfs':   (100, 200, 255),
        'astar': (255, 170, 60),
        'dfs':   (220, 80, 255),
        None:    (145, 120, 190),
    },
)

THEMES = [NEON_DARK, FOREST, OCEAN, SUNSET, MIDNIGHT]
DEFAULT_THEME = 0

# ---------------------------------------------------------------------------
# Estados de la aplicación
# ---------------------------------------------------------------------------
GENERATING     = 'generating'
READY          = 'ready'
SOLVING        = 'solving'
SOLVED         = 'solved'
PAUSED         = 'paused'
PAUSED_PATH    = 'paused_path'
ANIMATING_PATH = 'animating_path'

# ---------------------------------------------------------------------------
# Velocidad de animación
# ---------------------------------------------------------------------------
SPEED_MIN_MS     = 1
SPEED_MAX_MS     = 300
SPEED_DEFAULT_MS = 10
SPEED_STEP       = 5

# ---------------------------------------------------------------------------
# Textos de estado
# ---------------------------------------------------------------------------
STATE_LABELS = {
    GENERATING:     'Generando...',
    READY:          'Listo',
    SOLVING:        'Resolviendo',
    SOLVED:         'Resuelto  \u2713',
    PAUSED:         'PAUSADO',
    PAUSED_PATH:    'PAUSADO (ruta)',
    ANIMATING_PATH: 'Dibujando camino...',
}

ALGO_LABELS = {
    'bfs':   'BFS',
    'astar': 'A*',
    'dfs':   'DFS',
    None:    '\u2014',
}
