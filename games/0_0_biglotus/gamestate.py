"""Handles the state and output for a single Big Lotus simulation round."""

from game_override import GameStateOverride


class GameState(GameStateOverride):
    """Handle all game-logic and event updates for a given simulation number."""

    def run_spin(self, sim, simulation_seed=None):
        """Base-game entry point for a single simulation.

        Structure follows the standard pattern:
        1. Reset book and draw board.
        2. Evaluate wins and emit events.
        3. Check for free-spin entry.
        4. Verify acceptance criteria / repeat if necessary.
        """
        # Seed RNG for reproducibility
        self.reset_seed(sim)
        self.repeat = True
        while self.repeat:
            self.reset_book()
            self.draw_board()

            # Evaluate base-game line wins and emit events
            self.evaluate_lines_board()

            # Update basegame win allocation
            self.win_manager.update_gametype_wins(self.gametype)

            # Free-spin entry from basegame (Scatters, Golden Lotus details
            # are handled in executables / calculations)
            if self.check_fs_condition():
                self.run_freespin_from_base()

            # Final payout checks and acceptance criteria
            self.evaluate_finalwin()
            self.check_repeat()

        self.imprint_wins()

    def run_freespin(self):
        """Free-spin loop.

        Golden Lotus, symbol conversions and additional spin-awards are
        implemented within executables/calculations. Here we follow the
        standard free-spin structure.
        """
        self.reset_fs_spin()
        while self.fs < self.tot_fs:
            self.update_freespin()
            self.draw_board()

            # Evaluate free-spin line wins and emit events
            self.evaluate_lines_board()

            # Handle re-triggers if conditions are met
            if self.check_fs_condition():
                self.update_fs_retrigger_amt()

            # Attribute wins to the current gametype (freegame)
            self.win_manager.update_gametype_wins(self.gametype)

        self.end_freespin()
