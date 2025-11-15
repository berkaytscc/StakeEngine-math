from game_calculations import GameCalculations
from src.events.events import win_info_event, set_win_event, set_total_event


class GameExecutables(GameCalculations):
    """Xmas game specific executable helpers (currently all logic lives in GameCalculations/GameState)."""

    def record_xmas_win(self, symbol_value: float | None, multiplier: int | None, win: float) -> None:
        """
        Record a simple win structure so that books clearly show:
        - which symbol value landed
        - which multiplier landed (if any)
        """
        # Only record positive wins; 0x0 outcomes have no symbol/multiplier.
        if win <= 0:
            return

        # Fallbacks in case symbol/mult are None (should not happen for win > 0)
        base_symbol = symbol_value if symbol_value is not None else 0.0
        base_mult = multiplier if multiplier is not None else 1

        self.win_data = {
            "totalWin": win,
            "wins": [
                {
                    "symbol": "XMAS",
                    "kind": 1,
                    "win": win,
                    "positions": [],
                    "meta": {
                        "symbolValue": base_symbol,
                        "multiplier": base_mult,
                        # Used by generic win_info_event; equals win before multiplier
                        "winWithoutMult": base_symbol,
                    },
                }
            ],
        }

        # Emit standard win events so books_* files capture the meta information.
        win_info_event(self, include_padding_index=False)
        set_win_event(self)
        set_total_event(self)

