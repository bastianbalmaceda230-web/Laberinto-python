"""
main.py – Generador y Resolvedor de Laberintos (Pygame) — Visual Overhaul.

Controles:
  R          → Generar nuevo laberinto
  S          → Ciclar tamaño (S → M → L → XL)
  T          → Ciclar tema visual (5 temas)
  H          → Alternar mapa de calor
  V          → Alternar números de orden de visita
  1          → Resolver con BFS
  2          → Resolver con A*
  3          → Resolver con DFS
  I + 1/2/3  → Resolución instantánea (mantener I y pulsar 1/2/3)
  ESPACIO    → Pausar / Reanudar (funciona en SOLVING y ANIMATING_PATH)
  + / -      → Aumentar / Disminuir velocidad de animación
  ESC / Q    → Salir
"""

import math
import random
import sys
import time

import pygame

from maze_generator import Maze
from maze_solver import bfs, astar, dfs
from config import (
    WINDOW_WIDTH, SIDE_PANEL_WIDTH, WINDOW_TOTAL_WIDTH, WINDOW_HEIGHT,
    MAZE_SIZES, SIZE_LABELS, THEMES, DEFAULT_THEME,
    GENERATING, READY, SOLVING, SOLVED, PAUSED, PAUSED_PATH, ANIMATING_PATH,
    SPEED_MIN_MS, SPEED_MAX_MS, SPEED_DEFAULT_MS, SPEED_STEP,
    STATE_LABELS, ALGO_LABELS,
)


# ---------------------------------------------------------------------------
# Helpers de dibujo
# ---------------------------------------------------------------------------

def lerp_color(c1, c2, t):
    t = max(0.0, min(1.0, t))
    return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))


def darken(color, factor=0.6):
    return tuple(int(c * factor) for c in color)


def lighten(color, factor=1.4):
    return tuple(min(255, int(c * factor)) for c in color)


def draw_rounded_rect(surface, color, rect, radius=6):
    pygame.draw.rect(surface, color, rect, border_radius=radius)


def draw_text(surface, font, text, pos, color, align='left'):
    surf = font.render(text, True, color)
    if align == 'right':
        pos = (pos[0] - surf.get_width(), pos[1])
    elif align == 'center':
        pos = (pos[0] - surf.get_width() // 2, pos[1])
    surface.blit(surf, pos)
    return surf.get_width()


def draw_progress_bar(surface, rect, ratio, color, bg_color):
    ratio = max(0.0, min(1.0, ratio))
    draw_rounded_rect(surface, bg_color, rect, radius=3)
    if ratio > 0:
        fill_rect = pygame.Rect(rect.x + 1, rect.y + 1,
                                int((rect.w - 2) * ratio), rect.h - 2)
        draw_rounded_rect(surface, color, fill_rect, radius=2)


def draw_3d_wall(surface, x1, y1, x2, y2, thickness, base_color, light_color, dark_color):
    pygame.draw.line(surface, base_color, (x1, y1), (x2, y2), thickness)
    hw = max(1, thickness // 2)
    if y1 == y2:
        pygame.draw.line(surface, light_color, (x1, y1 - hw), (x2, y2 - hw), 1)
        pygame.draw.line(surface, dark_color,  (x1, y1 + hw), (x2, y2 + hw), 1)
    else:
        pygame.draw.line(surface, light_color, (x1 - hw, y1), (x2 - hw, y2), 1)
        pygame.draw.line(surface, dark_color,  (x1 + hw, y1), (x2 + hw, y2), 1)


def draw_glow(surface, color, center, radius, alpha=60):
    glow_surf = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
    for i in range(radius, 0, -1):
        a = alpha * (radius - i) // radius
        pygame.draw.circle(glow_surf, (*color[:3], a), (radius, radius), i)
    surface.blit(glow_surf, (center[0] - radius, center[1] - radius),
                 special_flags=pygame.BLEND_ALPHA_SDL2)


# ---------------------------------------------------------------------------
# Clase principal de la aplicación
# ---------------------------------------------------------------------------

class App:
    _ALGO_ORDER = ['bfs', 'astar', 'dfs']

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WINDOW_TOTAL_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption('Laberinto – Generador & Solucionador')

        # Ícono generado programáticamente
        _icon = pygame.Surface((32, 32), pygame.SRCALPHA)
        _icon.fill((10, 10, 18))
        pygame.draw.circle(_icon, (40, 40, 90),   (16, 16), 15)
        pygame.draw.circle(_icon, (100, 210, 255), (16, 16), 12, 2)
        pygame.draw.circle(_icon, (50, 255, 140),  (8,  8),  4)
        pygame.draw.circle(_icon, (255, 70, 100),  (24, 24), 4)
        pygame.display.set_icon(_icon)

        self.clock = pygame.time.Clock()
        self.frame = 0

        # Fuentes
        self.font_banner = pygame.font.SysFont('Consolas', 30, bold=True)
        self.font_large  = pygame.font.SysFont('Consolas', 17, bold=True)
        self.font_medium = pygame.font.SysFont('Consolas', 14)
        self.font_small  = pygame.font.SysFont('Consolas', 12)
        self.font_tiny   = pygame.font.SysFont('Consolas', 11)

        # Tema
        self.theme_index = DEFAULT_THEME
        self.theme = THEMES[self.theme_index]

        # Tamaño actual
        self.size_index = 1

        # Caché de la superficie del laberinto (válido en READY/SOLVED sin dinámica)
        self._maze_surf: pygame.Surface | None = None
        self._maze_dirty: bool = True

        # Estadísticas por algoritmo
        self.algo_stats: dict = {}

        # Toggles visuales
        self._show_heat_map = False
        self._show_visit_numbers = False

        # Partículas
        self.particles: list[dict] = []
        self._particle_cap = 150

        # Ripples
        self._ripples: list[dict] = []

        # Banner de resolución (fade-in al resolver)
        self._solved_banner_showing: bool = False
        self._solved_banner_alpha: int = 0

        # Iniciar primer laberinto
        self._new_maze()

    # ------------------------------------------------------------------
    # Gestión del estado
    # ------------------------------------------------------------------

    def _new_maze(self):
        rows, cols = MAZE_SIZES[SIZE_LABELS[self.size_index]]
        self.maze = Maze(rows, cols)
        self.cell_size = WINDOW_WIDTH // max(rows, cols)

        self.gen = self.maze.generate()
        self.state = GENERATING
        self.algorithm: str | None = None
        self.solver_gen = None
        self.algo_stats = {}

        self._reset_state_data()
        self.anim_speed = SPEED_DEFAULT_MS
        self.last_step_time = 0
        self.start_time = 0.0
        self.elapsed = 0.0
        self.explored_count = 0
        self.path_len = 0

        self._visit_order: dict = {}
        self._visit_counter = 0

        self._path_anim_index = 0
        self._path_full: list = []

        # Limpiar efectos visuales
        self.particles.clear()
        self._ripples.clear()

        # Resetear toggles, banner y caché al cambiar de laberinto
        self._show_heat_map = False
        self._show_visit_numbers = False
        self._solved_banner_showing = False
        self._solved_banner_alpha = 0
        self._maze_dirty = True

    def _reset_state_data(self):
        self.state_data = {
            'explored':    set(),
            'frontier':    [],
            'current':     None,
            'path':        None,
            'gen_current': (0, 0),
        }

    def _start_solver(self, algo_key: str):
        if self.state not in (READY, SOLVED):
            return
        solvers = {'bfs': bfs, 'astar': astar, 'dfs': dfs}
        self.solver_gen = solvers[algo_key](self.maze)
        self.algorithm = algo_key
        self.state = SOLVING
        self.state_data = {
            'explored':    set(),
            'frontier':    [],
            'current':     None,
            'path':        None,
            'gen_current': None,
        }
        self._visit_order = {}
        self._visit_counter = 0
        self.start_time = time.time()
        self.elapsed = 0.0
        self.explored_count = 0
        self.path_len = 0
        self._path_anim_index = 0
        self._path_full = []
        self.particles.clear()
        self._ripples.clear()
        self._solved_banner_showing = False
        self._maze_dirty = True

    def _solve_instant(self, algo_key: str):
        if self.state not in (READY, SOLVED):
            return
        solvers = {'bfs': bfs, 'astar': astar, 'dfs': dfs}
        gen = solvers[algo_key](self.maze)
        t0 = time.time()
        step = None
        for step in gen:
            pass
        elapsed = time.time() - t0

        if step:
            self.state_data['explored'] = step['explored']
            self.state_data['frontier'] = []
            self.state_data['current'] = None
            self.explored_count = len(step['explored'])
            if step.get('path'):
                self.state_data['path'] = set(step['path'])
                self._path_full = step['path']
                self.path_len = len(step['path'])
            else:
                self.state_data['path'] = None
                self.path_len = 0

        self.algorithm = algo_key
        self.elapsed = elapsed
        self._save_algo_stats(elapsed)
        self.state = SOLVED
        self._maze_dirty = True
        self._solved_banner_showing = True
        self._solved_banner_alpha = 0

    def _save_algo_stats(self, elapsed: float):
        self.algo_stats[self.algorithm] = {
            'explored': self.explored_count,
            'path':     self.path_len,
            'time':     elapsed,
        }

    def _next_size(self):
        self.size_index = (self.size_index + 1) % len(SIZE_LABELS)
        self._new_maze()

    def _cycle_theme(self):
        self.theme_index = (self.theme_index + 1) % len(THEMES)
        self.theme = THEMES[self.theme_index]
        self._maze_dirty = True

    # ------------------------------------------------------------------
    # Animación por pasos
    # ------------------------------------------------------------------

    def _step_animation(self, current_time: int):
        if current_time - self.last_step_time < self.anim_speed:
            return
        self.last_step_time = current_time

        if self.state == GENERATING:
            self._step_generate()
        elif self.state == SOLVING and self.solver_gen:
            self._step_solve()
        elif self.state == ANIMATING_PATH:
            self._step_path_anim()
        # PAUSED y PAUSED_PATH no avanzan

    def _step_generate(self):
        try:
            step = next(self.gen)
            self.state_data['gen_current'] = step['current']
            if step['done']:
                self.state = READY
                self.state_data['gen_current'] = None
                self._maze_dirty = True
        except StopIteration:
            self.state = READY
            self.state_data['gen_current'] = None
            self._maze_dirty = True

    def _step_solve(self):
        try:
            step = next(self.solver_gen)
            self.state_data['explored'] = step['explored']
            self.state_data['frontier'] = step['frontier']
            self.state_data['current'] = step['current']

            for cell in step['explored']:
                if cell not in self._visit_order:
                    self._visit_order[cell] = self._visit_counter
                    self._visit_counter += 1

            self.explored_count = len(step['explored'])

            # Partículas en la celda activa
            current = step.get('current')
            if current:
                cx = current[1] * self.cell_size + self.cell_size // 2
                cy = current[0] * self.cell_size + self.cell_size // 2
                self._emit_sparkles((cx, cy), self.theme.color_current, 5)

            if step['done']:
                self.elapsed = time.time() - self.start_time
                self.state_data['current'] = None
                self.state_data['frontier'] = []
                if step.get('path'):
                    self._path_full = step['path']
                    self.path_len = len(self._path_full)
                    self._path_anim_index = 0
                    self.state_data['path'] = set()
                    self.state = ANIMATING_PATH
                else:
                    self.state = SOLVED
                    self._maze_dirty = True
                    self._solved_banner_showing = True
                    self._solved_banner_alpha = 0
                self._save_algo_stats(self.elapsed)

        except StopIteration:
            self.elapsed = time.time() - self.start_time
            self.state = SOLVED
            self._maze_dirty = True

    def _step_path_anim(self):
        if self._path_anim_index < len(self._path_full):
            cell = self._path_full[self._path_anim_index]
            self.state_data['path'].add(cell)

            # Partículas a lo largo del camino
            cx = cell[1] * self.cell_size + self.cell_size // 2
            cy = cell[0] * self.cell_size + self.cell_size // 2
            self._emit_sparkles((cx, cy), self.theme.color_path, 2)

            self._path_anim_index += 1
        else:
            self.state = SOLVED
            self._maze_dirty = True
            self._solved_banner_showing = True
            self._solved_banner_alpha = 0

    # ------------------------------------------------------------------
    # Partículas
    # ------------------------------------------------------------------

    def _emit_sparkles(self, center, color, count=3):
        for _ in range(count):
            if len(self.particles) >= self._particle_cap:
                self.particles.pop(0)
            angle = random.uniform(0, math.tau)
            speed = random.uniform(0.5, 2.0)
            self.particles.append({
                'x': center[0],
                'y': center[1],
                'vx': math.cos(angle) * speed,
                'vy': math.sin(angle) * speed,
                'life': random.uniform(15, 35),
                'max_life': 35,
                'color': color,
                'size': random.uniform(1.5, 3.5),
            })

    def _update_particles(self, dt):
        dead = []
        for p in self.particles:
            p['x'] += p['vx']
            p['y'] += p['vy']
            p['vx'] *= 0.96
            p['vy'] *= 0.96
            p['life'] -= 1
            if p['life'] <= 0:
                dead.append(p)
        for p in dead:
            self.particles.remove(p)

    def _draw_particles(self, surface):
        if not self.particles:
            return
        for p in self.particles:
            t = p['life'] / p['max_life']
            size = p['size'] * (0.3 + 0.7 * t)
            color_rgb = lerp_color(p['color'], (255, 255, 255), 1 - t)
            pygame.draw.circle(surface, color_rgb,
                               (int(p['x']), int(p['y'])), max(1, int(size)))

    def _emit_ripple(self, center):
        self._ripples.append({
            'center': center,
            'frame': 0,
            'max_frame': 15,
        })

    def _update_ripples(self):
        self._ripples = [r for r in self._ripples if r['frame'] < r['max_frame']]
        for r in self._ripples:
            r['frame'] += 1

    def _draw_ripples(self, surface, theme):
        cs = self.cell_size
        for r in self._ripples:
            progress = r['frame'] / r['max_frame']
            radius = int(cs * 0.3 + cs * progress * 0.7)
            alpha = int((1 - progress) * 60)
            pygame.draw.circle(surface, (*theme.color_current, alpha),
                               r['center'], radius, max(1, int(2 * (1 - progress))))

    # ------------------------------------------------------------------
    # Dibujo del laberinto
    # ------------------------------------------------------------------

    def _get_cell_color(self, r, c, explored, frontier_set, current, path_set, gen_cur):
        t = self.theme
        pos = (r, c)

        if pos in path_set:
            return t.color_path
        if current and pos == current:
            return t.color_current
        if pos in frontier_set:
            return t.color_frontier
        if pos in explored:
            if self._show_heat_map:
                order = self._visit_order.get(pos, 0)
                max_order = max(self._visit_order.values(), default=1)
                heat_t = order / max_order if max_order > 0 else 0
                if heat_t < 0.33:
                    return lerp_color((20, 60, 180), (60, 180, 255), heat_t * 3)
                elif heat_t < 0.66:
                    return lerp_color((60, 180, 255), (255, 220, 80), (heat_t - 0.33) * 3)
                else:
                    return lerp_color((255, 220, 80), (255, 80, 60), (heat_t - 0.66) * 3)
            order = self._visit_order.get(pos, 0)
            max_order = max(self._visit_order.values(), default=1)
            t_val = order / max_order if max_order > 0 else 0
            return lerp_color(t.color_explored_base, t.color_explored_recent, t_val)
        if gen_cur and pos == gen_cur:
            return t.color_gen_current
        return t.color_unexplored

    def _draw_maze(self):
        t = self.theme
        rows = self.maze.rows
        cols = self.maze.cols
        cs   = self.cell_size

        explored     = self.state_data.get('explored', set())
        frontier     = self.state_data.get('frontier', [])
        current      = self.state_data.get('current')
        path_set     = self.state_data.get('path') or set()
        gen_cur      = self.state_data.get('gen_current')
        frontier_set = set(frontier)

        # Usar caché en estados estáticos sin efectos dinámicos
        is_static = self.state in (READY, SOLVED)
        use_cache = (
            is_static
            and not self._maze_dirty
            and self._maze_surf is not None
            and not self.particles
            and not self._ripples
        )
        if use_cache:
            self.screen.blit(self._maze_surf, (0, 0))
            return

        maze_surf = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        maze_surf.fill(t.bg_maze)

        # Celdas con color y bisel
        bevel_w = max(1, cs // 14)
        for r in range(rows):
            for c in range(cols):
                x = c * cs
                y = r * cs
                rect = pygame.Rect(x, y, cs, cs)
                color = self._get_cell_color(r, c, explored, frontier_set,
                                              current, path_set, gen_cur)
                maze_surf.fill(color, rect)

                if cs >= 6:
                    pygame.draw.line(maze_surf, t.cell_bevel_dark,
                                     (x, y), (x + cs, y), bevel_w)
                    pygame.draw.line(maze_surf, t.cell_bevel_dark,
                                     (x, y), (x, y + cs), bevel_w)
                    pygame.draw.line(maze_surf, t.cell_bevel_light,
                                     (x, y + cs - bevel_w), (x + cs, y + cs - bevel_w), bevel_w)
                    pygame.draw.line(maze_surf, t.cell_bevel_light,
                                     (x + cs - bevel_w, y), (x + cs - bevel_w, y + cs), bevel_w)

        # Marcadores inicio/meta con glow
        start_center = (cs // 2, cs // 2)
        goal_center  = ((cols - 1) * cs + cs // 2, (rows - 1) * cs + cs // 2)
        glow_radius  = max(8, cs * 2 // 3)
        draw_glow(maze_surf, t.color_start, start_center, glow_radius, alpha=35)
        draw_glow(maze_surf, t.color_goal,  goal_center,  glow_radius, alpha=35)

        # Pulsación de glow al resolver
        if self.state in (SOLVING, ANIMATING_PATH, SOLVED):
            pulse = 20 + int(15 * math.sin(self.frame * 0.05))
            draw_glow(maze_surf, t.color_start, start_center, glow_radius, alpha=pulse)
            draw_glow(maze_surf, t.color_goal,  goal_center,  glow_radius, alpha=pulse)

        start_rect = pygame.Rect(0, 0, cs, cs)
        goal_rect  = pygame.Rect((cols - 1) * cs, (rows - 1) * cs, cs, cs)
        draw_rounded_rect(maze_surf, t.color_start, start_rect.inflate(-3, -3), radius=4)
        draw_rounded_rect(maze_surf, t.color_goal,  goal_rect.inflate(-3, -3),  radius=4)

        # Símbolos S/G en inicio y meta
        if cs >= 12:
            sym_font  = self.font_small if cs >= 18 else self.font_tiny
            fh        = sym_font.get_height()
            sym_col_s = darken(t.color_start, 0.32)
            sym_col_g = darken(t.color_goal,  0.32)
            draw_text(maze_surf, sym_font, 'S',
                      (start_center[0], start_center[1] - fh // 2),
                      sym_col_s, align='center')
            draw_text(maze_surf, sym_font, 'G',
                      (goal_center[0],  goal_center[1]  - fh // 2),
                      sym_col_g, align='center')

        # Paredes 3D
        wt = max(2, cs // 8)
        if cs >= 4:
            for r in range(rows):
                for c in range(cols):
                    cell = self.maze.grid[r][c]
                    x = c * cs
                    y = r * cs
                    if cell.walls['N']:
                        draw_3d_wall(maze_surf, x, y, x + cs, y, wt,
                                     t.wall_color, t.wall_shadow_light, t.wall_shadow_dark)
                    if cell.walls['S']:
                        draw_3d_wall(maze_surf, x, y + cs, x + cs, y + cs, wt,
                                     t.wall_color, t.wall_shadow_light, t.wall_shadow_dark)
                    if cell.walls['W']:
                        draw_3d_wall(maze_surf, x, y, x, y + cs, wt,
                                     t.wall_color, t.wall_shadow_light, t.wall_shadow_dark)
                    if cell.walls['E']:
                        draw_3d_wall(maze_surf, x + cs, y, x + cs, y + cs, wt,
                                     t.wall_color, t.wall_shadow_light, t.wall_shadow_dark)

        # Números de orden de visita (toggle V)
        if self._show_visit_numbers and cs >= 14:
            for (rr, cc), order in self._visit_order.items():
                nx = cc * cs + cs // 2
                ny = rr * cs + cs // 2 - 3
                draw_text(maze_surf, self.font_tiny, str(order), (nx, ny),
                          (255, 255, 255), align='center')

        # Efectos dinámicos
        self._draw_ripples(maze_surf, t)
        self._draw_particles(maze_surf)

        # Guardar en caché si no hay dinámica y el estado es estático
        if is_static and not self.particles and not self._ripples:
            self._maze_surf = maze_surf.copy()
            self._maze_dirty = False

        self.screen.blit(maze_surf, (0, 0))

    # ------------------------------------------------------------------
    # Panel lateral con cards
    # ------------------------------------------------------------------

    def _draw_card(self, surface, rect, title_lines, items, accent_color, fill_color, border_color):
        draw_rounded_rect(surface, fill_color, rect, radius=8)
        pygame.draw.rect(surface, border_color, rect, 1, border_radius=8)
        cy = rect.y + 8
        xl = rect.x + 10
        xr = rect.right - 10
        for line in title_lines:
            if isinstance(line, tuple):
                text, line_color = line
            else:
                text, line_color = line, accent_color
            draw_text(surface, self.font_small, text, (xl, cy), line_color)
            cy += 14
        for label, value, val_color in items:
            draw_text(surface, self.font_tiny, label, (xl, cy), self.theme.text_muted)
            if value:
                draw_text(surface, self.font_tiny, value, (xr, cy),
                          val_color or self.theme.text_primary, align='right')
            cy += 13

    def _draw_separator(self, surface, x, y, w, color):
        pygame.draw.line(surface, color, (x, y), (x + w, y), 1)

    def _draw_panel(self):
        t  = self.theme
        px = WINDOW_WIDTH
        pw = SIDE_PANEL_WIDTH
        ph = WINDOW_HEIGHT
        xl = px + 10
        xr = px + pw - 10
        gap = 6  # gap uniforme entre cards

        panel_rect = pygame.Rect(px, 0, pw, ph)
        self.screen.fill(t.bg_panel, panel_rect)
        pygame.draw.line(self.screen, t.border_color, (px, 0), (px, ph), 2)

        y      = 12
        card_w = pw - 16
        card_x = px + 8
        inner_w = card_w - 20  # ancho útil dentro de una card (sin padding)

        # ---- Card 1: Título + Estado ----
        state_label = STATE_LABELS.get(self.state, self.state)
        state_color = (
            t.text_success if self.state == SOLVED else
            t.text_warning if self.state in (PAUSED, PAUSED_PATH, GENERATING)
            else t.text_primary
        )
        card_h = 56
        card_rect = pygame.Rect(card_x, y, card_w, card_h)
        draw_rounded_rect(self.screen, t.bg_card, card_rect, radius=8)
        pygame.draw.rect(self.screen, t.border_color, card_rect, 1, border_radius=8)
        # Tema arriba a la derecha
        draw_text(self.screen, self.font_tiny, t.name, (xr, card_rect.y + 4),
                  t.text_muted, align='right')
        # Título centrado
        draw_text(self.screen, self.font_large, 'LABERINTO',
                  (px + pw // 2, card_rect.y + 18), t.text_accent, align='center')
        # Estado debajo del título
        draw_text(self.screen, self.font_small, state_label,
                  (px + pw // 2, card_rect.y + 38), state_color, align='center')
        y += card_h + gap

        # ---- Card 2: Algoritmo + Tamaño + Velocidad (barra incluida) ----
        algo_color = t.algo_colors.get(self.algorithm, t.text_secondary)
        algo_label = ALGO_LABELS.get(self.algorithm, '\u2014')
        size_key   = SIZE_LABELS[self.size_index]
        rows, cols = MAZE_SIZES[size_key]
        card_h = 64  # 3 filas de items + título implícito + barra
        card_rect = pygame.Rect(card_x, y, card_w, card_h)
        draw_rounded_rect(self.screen, t.bg_card, card_rect, radius=8)
        pygame.draw.rect(self.screen, t.border_color, card_rect, 1, border_radius=8)
        cy = card_rect.y + 8
        row_items = [
            ('ALGORITMO', algo_label, algo_color),
            ('TAMAÑO', f'{size_key} ({cols}×{rows})', t.text_primary),
        ]
        for label, value, vc in row_items:
            draw_text(self.screen, self.font_tiny, label, (xl, cy), t.text_muted)
            draw_text(self.screen, self.font_tiny, value, (xr, cy), vc, align='right')
            cy += 13
        # Barra de velocidad
        draw_text(self.screen, self.font_tiny, 'VELOCIDAD', (xl, cy), t.text_muted)
        speed_ratio = 1.0 - (self.anim_speed - SPEED_MIN_MS) / (SPEED_MAX_MS - SPEED_MIN_MS)
        bar_w = card_w - 24
        bar_rect = pygame.Rect(card_rect.x + 10 + 4, cy + 1, bar_w, 5)
        draw_progress_bar(self.screen, bar_rect, speed_ratio, t.text_accent, t.bg_panel_section)
        draw_text(self.screen, self.font_tiny, f'{self.anim_speed}ms',
                  (xr, cy), t.text_primary, align='right')
        y += card_h + gap

        # ---- Card 3: Métricas ----
        elapsed_now = (
            self.elapsed if self.state in (SOLVED, ANIMATING_PATH)
            else (time.time() - self.start_time if self.start_time > 0 else 0)
        )
        fps_val = int(self.clock.get_fps())
        card_h = 8 + 14 + 4 * 13 + 2
        self._draw_card(self.screen, pygame.Rect(card_x, y, card_w, card_h),
                        [('MÉTRICAS', t.text_muted)],
                        [
                            ('Exploradas', str(self.explored_count),       t.text_primary),
                            ('Camino',     str(self.path_len) if self.path_len > 0 else '—', t.text_primary),
                            ('Tiempo',     f'{elapsed_now:.3f}s',           t.text_primary),
                            ('FPS',        str(fps_val),                   t.text_muted),
                        ],
                        t.text_muted, t.bg_card, t.border_color)
        y += card_h + gap

        # ---- Barra de generación (solo visible durante GENERATING) ----
        if self.state == GENERATING and self.maze:
            total = self.maze.rows * self.maze.cols
            gen_cur = self.state_data.get('gen_current')
            if gen_cur:
                visited_count = sum(1 for row in self.maze.grid for c in row if c.visited)
                ratio = visited_count / total if total > 0 else 0
                # mini-card para la barra de generación
                gen_card_h = 26
                gen_card_rect = pygame.Rect(card_x, y, card_w, gen_card_h)
                draw_rounded_rect(self.screen, t.bg_card, gen_card_rect, radius=8)
                pygame.draw.rect(self.screen, t.border_color, gen_card_rect, 1, border_radius=8)
                draw_text(self.screen, self.font_tiny, 'GENERANDO', (xl, gen_card_rect.y + 4),
                          t.text_warning)
                gen_bar = pygame.Rect(card_x + 8, gen_card_rect.y + 16, card_w - 16, 6)
                draw_progress_bar(self.screen, gen_bar, ratio,
                                  t.color_gen_current, t.bg_panel_section)
                y += gen_card_h + gap

        # ---- Card 4: Comparativa de algoritmos ----
        if self.algo_stats:
            col_w = inner_w // 4
            col_x = [xl + 2, xl + col_w, xl + col_w * 2, xl + col_w * 3]
            row_data = []
            for algo_key in self._ALGO_ORDER:
                if algo_key not in self.algo_stats:
                    continue
                stats  = self.algo_stats[algo_key]
                algo_c = t.algo_colors.get(algo_key, t.text_secondary)
                row_data.append((
                    ALGO_LABELS[algo_key],
                    str(stats['explored']),
                    str(stats['path']) if stats['path'] > 0 else '—',
                    f"{stats['time']:.2f}",
                    algo_c,
                    algo_key == self.algorithm,
                ))
            if row_data:
                card_h = 20 + len(row_data) * 14 + 8
                card_rect = pygame.Rect(card_x, y, card_w, card_h)
                draw_rounded_rect(self.screen, t.bg_card, card_rect, radius=8)
                pygame.draw.rect(self.screen, t.border_color, card_rect, 1, border_radius=8)
                cy = card_rect.y + 8
                draw_text(self.screen, self.font_small, 'COMPARATIVA', (xl, cy), t.text_muted)
                cy += 14
                for i, h in enumerate(['Algo', 'Exp.', 'Path', 'Seg']):
                    draw_text(self.screen, self.font_tiny, h, (col_x[i], cy), t.text_muted)
                cy += 12
                for rd in row_data:
                    if rd[5]:
                        hl_rect = pygame.Rect(xl - 2, cy - 1, card_w - 18, 12)
                        draw_rounded_rect(self.screen, t.bg_panel_section, hl_rect, radius=3)
                    for i, v in enumerate(rd[:4]):
                        draw_text(self.screen, self.font_tiny, v, (col_x[i], cy), rd[4])
                    cy += 13
                y += card_h + gap

        # ---- Card 5: Leyenda (2 columnas) ----
        legend = [
            (t.color_start,          'Inicio'),
            (t.color_goal,           'Meta'),
            (t.color_path,           'Camino'),
            (t.color_current,        'Activa'),
            (t.color_frontier,       'Frontera'),
            (t.color_explored_recent,'Explorada'),
        ]
        n_rows  = (len(legend) + 1) // 2
        col_mid_xl = xl + inner_w // 2
        card_h  = 8 + 14 + n_rows * 13 + 5
        card_rect = pygame.Rect(card_x, y, card_w, card_h)
        draw_rounded_rect(self.screen, t.bg_card, card_rect, radius=8)
        pygame.draw.rect(self.screen, t.border_color, card_rect, 1, border_radius=8)
        cy = card_rect.y + 8
        draw_text(self.screen, self.font_small, 'LEYENDA', (xl, cy), t.text_muted)
        cy += 14
        dot_size = 7
        for i, (color, label) in enumerate(legend):
            col   = i // n_rows
            row   = i % n_rows
            ox    = xl if col == 0 else col_mid_xl
            oy    = cy + row * 13
            dot_r = pygame.Rect(ox, oy + 2, dot_size, dot_size)
            draw_rounded_rect(self.screen, color, dot_r, radius=2)
            draw_text(self.screen, self.font_tiny, label,
                      (ox + dot_size + 5, oy), t.text_secondary)
        y += card_h + gap

        # ---- Indicadores de toggle activos ----
        toggle_parts = []
        if self._show_heat_map:
            toggle_parts.append('[H] Calor')
        if self._show_visit_numbers:
            toggle_parts.append('[V] Nums')
        if toggle_parts:
            draw_text(self.screen, self.font_tiny, ' | '.join(toggle_parts),
                      (px + pw // 2, y), t.text_warning, align='center')
            y += 14

        # ---- Separador antes de controles ----
        sep_y = y
        self._draw_separator(self.screen, xl, sep_y, card_w - 20, t.border_color)
        y = sep_y + 8

        # ---- Controles (anclados al fondo del panel) ----
        controls = [
            ('R',       'Nuevo laberinto'),
            ('S',       'Cambiar tamaño'),
            ('T',       'Tema visual'),
            ('1/2/3',   'BFS / A* / DFS'),
            ('I+1/2/3', 'Instantáneo'),
            ('ESPACIO', 'Pausar / Reanudar'),
            ('+ / -',   'Velocidad'),
            ('H / V',   'Calor / Números'),
            ('ESC / Q', 'Salir'),
        ]
        cy = ph - 12
        for key, desc in controls:
            draw_text(self.screen, self.font_tiny, desc, (xr, cy), t.text_muted, align='right')
            draw_text(self.screen, self.font_tiny, key,  (xl, cy), t.text_accent)
            cy -= 12

    # ------------------------------------------------------------------
    # Banner de resolución con fade-in
    # ------------------------------------------------------------------

    def _draw_solved_banner(self):
        """Overlay semitransparente sobre el laberinto al resolver."""
        if not self._solved_banner_showing:
            return

        # Fade-in progresivo
        self._solved_banner_alpha = min(220, self._solved_banner_alpha + 8)
        alpha = self._solved_banner_alpha

        t  = self.theme
        cx = WINDOW_WIDTH  // 2
        cy = WINDOW_HEIGHT // 2

        # Overlay oscuro sobre el laberinto
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, min(155, alpha)))
        self.screen.blit(overlay, (0, 0))

        if alpha < 20:
            return

        # Caja central
        box_w, box_h = 360, 172
        box_rect = pygame.Rect(cx - box_w // 2, cy - box_h // 2, box_w, box_h)

        box_surf = pygame.Surface((box_w, box_h), pygame.SRCALPHA)
        box_surf.fill((*t.bg_card, min(245, alpha + 25)))
        self.screen.blit(box_surf, box_rect.topleft)

        # Borde y línea de acento superior
        pygame.draw.rect(self.screen, t.text_accent, box_rect, 2, border_radius=14)
        pygame.draw.rect(self.screen, t.text_success,
                         pygame.Rect(box_rect.x + 2, box_rect.y + 2, box_w - 4, 3),
                         border_radius=2)

        # Texto principal
        draw_text(self.screen, self.font_banner, '¡RESUELTO!',
                  (cx, box_rect.y + 16), t.text_success, align='center')

        # Separador
        sep_y = box_rect.y + 56
        pygame.draw.line(self.screen, t.border_color,
                         (box_rect.x + 20, sep_y), (box_rect.right - 20, sep_y), 1)

        # Algoritmo
        algo_label = ALGO_LABELS.get(self.algorithm, '\u2014')
        algo_color = t.algo_colors.get(self.algorithm, t.text_secondary)
        draw_text(self.screen, self.font_medium, f'Algoritmo: {algo_label}',
                  (cx, sep_y + 10), algo_color, align='center')

        # Estadísticas en una fila
        stats    = self.algo_stats.get(self.algorithm, {})
        stat_y   = sep_y + 32
        exp_str  = f"Exp: {stats.get('explored', 0)}"
        path_str = f"Ruta: {stats.get('path', 0)}"
        time_str = f"T: {stats.get('time', 0):.3f}s"
        draw_text(self.screen, self.font_small, exp_str,
                  (box_rect.x + 18, stat_y), t.text_primary)
        draw_text(self.screen, self.font_small, path_str,
                  (cx, stat_y), t.text_primary, align='center')
        draw_text(self.screen, self.font_small, time_str,
                  (box_rect.right - 18, stat_y), t.text_primary, align='right')

        # Hint pulsante
        pulse      = int(140 + 80 * math.sin(self.frame * 0.08))
        hint_color = tuple(min(255, int(c * pulse / 200)) for c in t.text_muted)
        draw_text(self.screen, self.font_tiny,
                  'Presiona cualquier tecla para continuar',
                  (cx, box_rect.bottom - 20), hint_color, align='center')

    # ------------------------------------------------------------------
    # Bucle principal
    # ------------------------------------------------------------------

    def run(self):
        running = True
        while running:
            dt = self.clock.tick(60)
            self.frame += 1
            current_time = pygame.time.get_ticks()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

                elif event.type == pygame.KEYDOWN:
                    k = event.key

                    # Cerrar banner al pulsar casi cualquier tecla
                    if self._solved_banner_showing and k not in (
                            pygame.K_ESCAPE, pygame.K_q,
                            pygame.K_PLUS, pygame.K_KP_PLUS, pygame.K_EQUALS,
                            pygame.K_MINUS, pygame.K_KP_MINUS):
                        self._solved_banner_showing = False

                    if k in (pygame.K_ESCAPE, pygame.K_q):
                        running = False

                    elif k == pygame.K_r:
                        self._new_maze()

                    elif k == pygame.K_s:
                        self._next_size()

                    elif k == pygame.K_t:
                        self._cycle_theme()

                    elif k == pygame.K_h:
                        self._show_heat_map = not self._show_heat_map
                        self._maze_dirty = True

                    elif k == pygame.K_v:
                        self._show_visit_numbers = not self._show_visit_numbers
                        self._maze_dirty = True

                    # 1/2/3: si se mantiene I → instantáneo, si no → animado
                    elif k == pygame.K_1 and self.state in (READY, SOLVED):
                        if pygame.key.get_pressed()[pygame.K_i]:
                            self._solve_instant('bfs')
                        else:
                            self._start_solver('bfs')

                    elif k == pygame.K_2 and self.state in (READY, SOLVED):
                        if pygame.key.get_pressed()[pygame.K_i]:
                            self._solve_instant('astar')
                        else:
                            self._start_solver('astar')

                    elif k == pygame.K_3 and self.state in (READY, SOLVED):
                        if pygame.key.get_pressed()[pygame.K_i]:
                            self._solve_instant('dfs')
                        else:
                            self._start_solver('dfs')

                    elif k == pygame.K_SPACE:
                        if self.state == SOLVING:
                            self.state = PAUSED
                        elif self.state == PAUSED:
                            self.state = SOLVING
                        elif self.state == ANIMATING_PATH:
                            self.state = PAUSED_PATH
                        elif self.state == PAUSED_PATH:
                            self.state = ANIMATING_PATH

                    elif k in (pygame.K_PLUS, pygame.K_KP_PLUS, pygame.K_EQUALS):
                        self.anim_speed = max(SPEED_MIN_MS, self.anim_speed - SPEED_STEP)
                    elif k in (pygame.K_MINUS, pygame.K_KP_MINUS):
                        self.anim_speed = min(SPEED_MAX_MS, self.anim_speed + SPEED_STEP)

            # Actualizar simulación y efectos
            self._step_animation(current_time)
            self._update_particles(dt)
            self._update_ripples()

            # Dibujar
            self.screen.fill(self.theme.bg_maze)
            self._draw_maze()
            self._draw_panel()
            self._draw_solved_banner()
            pygame.display.flip()

        pygame.quit()
        sys.exit()


if __name__ == '__main__':
    App().run()
