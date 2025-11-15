"""Xmas game calculations."""

import random

from src.executables.executables import Executables
from src.calculations.statistics import get_random_outcome


class GameCalculations(Executables):
    """Game specific calculations for the Xmas game."""

    def _get_symbol_value(self) -> float:
        """Draw a symbol value with weights depending on mode and gametype."""
        # Decide which weight profile to use (mirror multiplier mode logic)
        if getattr(self, "gametype", self.config.basegame_type) == self.config.freegame_type or getattr(
            self, "betmode", ""
        ) == "freespins":
            mode_key = "freespins"
        elif getattr(self, "betmode", "") == "superbase":
            mode_key = "superbase"
        else:
            mode_key = "base"

        dist = self.config.symbol_weights.get(mode_key, {v: 1 for v in self.config.symbol_values})
        return float(get_random_outcome(dist))

    def _get_multiplier_value(self, is_freegame: bool) -> int:
        """Draw a multiplier value with weights depending on mode and gametype."""
        # Decide which weight profile to use
        if is_freegame or self.betmode == "freespins":
            mode_key = "freespins"
        elif self.betmode == "superbase":
            mode_key = "superbase"
        else:
            mode_key = "base"

        # Get configured weights, fall back to uniform if not defined
        dist = self.config.multiplier_weights.get(
            mode_key, {v: 1 for v in self.config.multiplier_values}
        )
        return int(get_random_outcome(dist))

    def generate_win(self, is_freegame: bool = False) -> tuple[float, float | None, int | None]:
        """
        Generate a single spin win:
        - Choose a symbol from the symbol set
        - Choose a multiplier from the multiplier set
        - Multiply and clamp at wincap
        """
        symbol = self._get_symbol_value()
        mult = self._get_multiplier_value(is_freegame=is_freegame)
        win = symbol * mult

        # Clamp by wincap expressed in x.
        clamped = min(win, self.config.wincap)
        return clamped, symbol, mult

    def should_trigger_freespins(self) -> bool:
        """Decide if freespins should trigger from a paid spin."""
        return random.random() < self.config.base_freespin_chance

    def should_retrigger_freespins(self) -> bool:
        """Decide if freespins should retrigger during the feature."""
        return random.random() < self.config.freespin_retrigger_chance


