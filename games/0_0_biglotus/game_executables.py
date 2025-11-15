from game_calculations import GameCalculations
from src.calculations.lines import Lines


class GameExecutables(GameCalculations):
    """Big Lotus game executables.

    For now this wires in standard line-win evaluation. Golden Lotus,
    Mystery Lotus and meter logic will be layered on top of this in
    dedicated calculation/executable helpers.
    """

    def evaluate_lines_board(self):
        """Populate win-data, record wins and emit line-win events."""
        self.win_data = Lines.get_lines(
            self.board,
            self.config,
            global_multiplier=self.global_multiplier,
        )
        Lines.record_lines_wins(self)
        self.win_manager.update_spinwin(self.win_data["totalWin"])
        Lines.emit_linewin_events(self)
