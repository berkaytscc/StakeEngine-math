from game_executables import GameExecutables
from src.calculations.statistics import get_random_outcome


class GameStateOverride(GameExecutables):
    """
    This class is is used to override or extend universal state.py functions.
    e.g: A specific game may have custom book properties to reset
    """

    def reset_book(self):
        """Reset game specific properties"""
        super().reset_book()

    def assign_special_sym_function(self):
        """Assign any per-symbol special functions.

        Big Lotus does not use random multipliers on wilds or other symbols in
        the base version we have implemented, so we leave this mapping empty
        for now. Golden Lotus multipliers are handled at the feature level,
        not as symbol attributes on the main reels.
        """
        self.special_symbol_functions = {}

    def assign_mult_property(self, symbol):
        """Placeholder for future multiplier logic (currently unused)."""
        return

    def check_game_repeat(self):
        if self.repeat == False:
            win_criteria = self.get_current_betmode_distributions().get_win_criteria()
            if win_criteria is not None and self.final_win != win_criteria:
                self.repeat = True
