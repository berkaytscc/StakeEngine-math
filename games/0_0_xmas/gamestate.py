"""Handles the state and output for a single Xmas simulation round."""

from game_override import GameStateOverride
from src.events.events import fs_trigger_event


class GameState(GameStateOverride):
    """Handle all game-logic and event updates for a given simulation number."""

    def run_spin(self, sim, simulation_seed=None):
        self.reset_seed(sim, simulation_seed)
        self.repeat = True
        while self.repeat:
            self.reset_book()

            if self.betmode == "freespins":
                # Buy bonus: jump straight into freespins with 7 spins.
                self.trigger_freespins(initial_spins=7, from_base=False)
            else:
                # Paid base/superbase spin
                # First decide if this spin should trigger freespins.
                # If freespins trigger, this spin is scatter-only: no base win is awarded.
                if self.should_trigger_freespins():
                    self.trigger_freespins(initial_spins=7, from_base=True)
                else:
                    base_win, symbol, mult = self.generate_win(is_freegame=False)
                    self.win_manager.update_spinwin(base_win)
                    self.win_manager.update_gametype_wins(self.gametype)
                    self.evaluate_wincap()

                    # Record symbol & multiplier information in events/books
                    self.record_xmas_win(symbol_value=symbol, multiplier=mult, win=base_win)

            self.evaluate_finalwin()

        self.imprint_wins()

    def trigger_freespins(self, initial_spins: int, from_base: bool) -> None:
        """Common entry point for starting the freespin feature."""
        # Initialise freespin state
        self.reset_fs_spin()
        self.tot_fs = initial_spins

        # This math-only game has no board, so there are no real scatter positions.
        # Create an empty scatter list so fs_trigger_event can run without errors.
        self.special_syms_on_board = {"scatter": []}

        # Emit initial trigger or enter-bonus event
        fs_trigger_event(
            self,
            include_padding_index=False,
            basegame_trigger=from_base,
            freegame_trigger=not from_base,
        )

        # Play out the feature
        self.run_freespin()

    def run_freespin(self):
        """Simple freespin loop with possible retriggers."""
        while self.fs < self.tot_fs and not self.wincap_triggered:
            # Increment FS counter and emit UPDATE_FS event
            self.update_freespin()

            win, symbol, mult = self.generate_win(is_freegame=True)
            self.win_manager.update_spinwin(win)
            self.win_manager.update_gametype_wins(self.gametype)
            self.evaluate_wincap()

            # Record symbol & multiplier information for each freespin
            self.record_xmas_win(symbol_value=symbol, multiplier=mult, win=win)

            # Retrigger: +3 freespins when "scatter" condition is met
            if self.should_retrigger_freespins():
                self.tot_fs += 3
                # Reuse the same empty scatter structure for retriggers
                if not hasattr(self, "special_syms_on_board"):
                    self.special_syms_on_board = {"scatter": []}
                fs_trigger_event(
                    self,
                    include_padding_index=False,
                    basegame_trigger=False,
                    freegame_trigger=True,
                )

        self.end_freespin()


