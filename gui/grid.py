"""
grid.py - draws the 9x9 Sudoku board and turns mouse positions into cells.

This file only DRAWS.  It reads the board through the small "game" interface
documented in game_screen.py (get_value, is_given, get_notes) and never
changes the game state.
"""
import pygame

from .buttons import COLORS, get_font


class SudokuGrid:
    THIN, THICK = 1, 4              # line widths: between cells / between boxes

    def __init__(self, x, y, cell=71):
        self.cell = cell
        self.rect = pygame.Rect(x, y, cell * 9, cell * 9)
        self.digit_font = get_font(int(cell * 0.62))
        self.given_font = get_font(int(cell * 0.62), bold=True)
        self.note_font = get_font(int(cell * 0.24))

    # ------------------------------------------------------------ geometry
    def cell_rect(self, row, col):
        return pygame.Rect(self.rect.x + col * self.cell,
                           self.rect.y + row * self.cell, self.cell, self.cell)

    def cell_at(self, pos):
        """(row, col) under the mouse, or None if the click is off the board."""
        if not self.rect.collidepoint(pos):
            return None
        return ((pos[1] - self.rect.y) // self.cell,
                (pos[0] - self.rect.x) // self.cell)

    @staticmethod
    def _are_peers(a, b):
        """True if two cells share a row, a column or a 3x3 box."""
        return (a[0] == b[0] or a[1] == b[1]
                or (a[0] // 3 == b[0] // 3 and a[1] // 3 == b[1] // 3))

    # ---------------------------------------------------------------- draw
    def draw(self, surf, game, selected=None, wrong=(), conflicts=()):
        """
        selected  - (row, col) or None
        wrong     - cells marked by the Check button
        conflicts - cells involved in a row/column/box duplicate (only those
                    cells are tinted, never the whole row)
        """
        for row in range(9):
            for col in range(9):
                self._draw_cell(surf, game, row, col, selected, wrong, conflicts)
        self._draw_lines(surf)

        if selected is not None:                         # selection outline
            pygame.draw.rect(surf, COLORS["accent"],
                             self.cell_rect(*selected).inflate(-2, -2), 4)

    def _draw_cell(self, surf, game, row, col, selected, wrong, conflicts):
        rect = self.cell_rect(row, col)
        cell = (row, col)
        given = game.is_given(row, col)

        # background colour, most important state first
        if cell in conflicts:
            fill = COLORS["conflict"]
        elif cell in wrong:
            fill = COLORS["wrong"]
        elif cell == selected:
            fill = COLORS["selected"]
        elif selected is not None and self._are_peers(cell, selected):
            fill = COLORS["peer"]
        elif given:
            fill = COLORS["fixed_cell"]
        else:
            fill = COLORS["empty_cell"]
        pygame.draw.rect(surf, fill, rect)

        value = game.get_value(row, col)
        if value:
            if given:
                font = self.given_font
            else:
                font = self.digit_font
            if cell in conflicts or cell in wrong:
                color = COLORS["white"]
            elif cell == selected:
                color = COLORS["accent"]
            elif given or (selected is not None and self._are_peers(cell, selected)):
                color = COLORS["white"]
            else:
                color = COLORS["accent"]
            text = font.render(str(value), True, color)
            surf.blit(text, text.get_rect(center=rect.center))
        else:
            notes = game.get_notes(row, col)
            if notes:
                note_color = (COLORS["white"] if cell in conflicts or cell in wrong
                              or (selected is not None
                                  and self._are_peers(cell, selected)
                                  and cell != selected)
                              else COLORS["accent"])
                for note in sorted(notes):
                    note_row = (note - 1) // 3
                    note_col = (note - 1) % 3
                    center = (rect.left + (note_col + 0.5) * rect.width / 3,
                              rect.top + (note_row + 0.5) * rect.height / 3)
                    text = self.note_font.render(str(note), True, note_color)
                    surf.blit(text, text.get_rect(center=center))

    def _draw_lines(self, surf):
        for row in range(10):
            width = self.THICK if row % 3 == 0 else self.THIN
            y = self.rect.top + row * self.cell
            pygame.draw.line(surf, COLORS["accent"], (self.rect.left, y),
                             (self.rect.right, y), width)
        for col in range(10):
            width = self.THICK if col % 3 == 0 else self.THIN
            x = self.rect.left + col * self.cell
            pygame.draw.line(surf, COLORS["accent"], (x, self.rect.top),
                             (x, self.rect.bottom), width)
