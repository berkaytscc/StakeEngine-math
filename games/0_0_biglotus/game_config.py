"""Big Lotus game configuration.

This file defines all math-facing configuration for the 0_0_biglotus game,
following the patterns described in docs/math_docs and the game readme.
"""

import os

from src.config.config import Config
from src.config.distributions import Distribution
from src.config.betmode import BetMode


class GameConfig(Config):
    """Game-specific configuration for Big Lotus."""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        super().__init__()
        # Core identifiers
        self.game_id = "0_0_biglotus"
        self.provider_number = 0
        self.working_name = "Big Lotus"
        # Max win is driven by Golden Lotus 5,000x prize
        self.wincap = 5000.0
        self.win_type = "lines"
        self.rtp = 0.9600

        # Use paths relative to this game folder (to avoid relying on any
        # external PATH_TO_GAMES setting from an installed package).
        base_dir = os.path.dirname(os.path.abspath(__file__))
        self.reels_path = os.path.join(base_dir, "reels")
        self.library_path = os.path.join(base_dir, "library")
        self.publish_path = os.path.join(self.library_path, "publish_files")

        # Game dimensions
        self.num_reels = 5
        self.num_rows = [6] * self.num_reels

        # Paytable (line pays, stake-multiplier units)
        # Wild and Panda both pay from 2 of a kind.
        self.paytable = {
            # Wild (W)
            (2, "W"): 0.25,
            (3, "W"): 1.00,
            (4, "W"): 5.00,
            (5, "W"): 75.00,
            # H1 – Panda
            (2, "H1"): 0.25,
            (3, "H1"): 1.00,
            (4, "H1"): 5.00,
            (5, "H1"): 75.00,
            # H2 – Pig
            (3, "H2"): 0.25,
            (4, "H2"): 1.00,
            (5, "H2"): 10.00,
            # H3 – Monkey
            (3, "H3"): 0.20,
            (4, "H3"): 0.80,
            (5, "H3"): 8.00,
            # H4 – Bird
            (3, "H4"): 0.15,
            (4, "H4"): 0.60,
            (5, "H4"): 6.00,
            # L1–L4 – low symbols (card suits), identical pays
            (3, "L1"): 0.05,
            (4, "L1"): 0.10,
            (5, "L1"): 0.20,
            (3, "L2"): 0.05,
            (4, "L2"): 0.10,
            (5, "L2"): 0.20,
            (3, "L3"): 0.05,
            (4, "L3"): 0.10,
            (5, "L3"): 0.20,
            (3, "L4"): 0.05,
            (4, "L4"): 0.10,
            (5, "L4"): 0.20,
        }

        # 50-line layout.
        # For now we adopt a standard 50-line style set: 20 classic lines plus
        # additional zig-zag variants to reach 50.
        # Line indices start at 1 to follow the sample games.
        self.paylines = self._construct_paylines()

        # Special symbols and attributes.
        # - wild: standard line-substitution.
        # - scatter: free-spin / meter trigger (reels 2–4 + via Golden Lotus).
        # - mystery: green Mystery Lotus symbol.
        # - golden: Golden Lotus / bamboo instant-win feature symbol.
        self.special_symbols = {
            "wild": ["W"],
            "scatter": ["SC"],
            "mystery": ["ML"],
            "golden": ["GL"],
        }

        self.include_padding = True

        # Free-spin trigger: by default, 3 scatters ⇒ 12 free spins in basegame.
        # Extra free-spin awards during Golden Lotus are handled in game logic,
        # not via this table.
        self.freespin_triggers = {
            self.basegame_type: {3: 12},
            self.freegame_type: {},
        }
        self.anticipation_triggers = {
            self.basegame_type: 2,  # anticipate when 2 scatters are visible
            self.freegame_type: 0,
        }

        # Reels – BR0: basegame, FR0: free spins.
        reels = {"BR0": "BR0.csv", "FR0": "FR0.csv"}
        self.reels = {}
        for r, f in reels.items():
            self.reels[r] = self.read_reels_csv(os.path.join(self.reels_path, f))

        # Padding reels just mirror the main strips for now.
        self.padding_reels[self.basegame_type] = self.reels["BR0"]
        self.padding_reels[self.freegame_type] = self.reels["FR0"]

        # Bet modes.
        # For now we define:
        # - base: normal game (spin cost = 1x bet)
        # A single base-mode distribution split is provided; buy-bonus
        # variations will be added on top of this in later iterations.
        base_freegame_condition = {
            "reel_weights": {
                self.basegame_type: {"BR0": 1},
                self.freegame_type: {"FR0": 1},
            },
            # Let scatters trigger freegames naturally from the reels; we don't
            # force-entry via the distribution here.
            "scatter_triggers": {},
            "force_wincap": False,
            "force_freegame": False,
        }

        basegame_condition = {
            "reel_weights": {self.basegame_type: {"BR0": 1}},
            "force_wincap": False,
            "force_freegame": False,
        }

        wincap_condition = {
            "reel_weights": {
                self.basegame_type: {"BR0": 1},
                self.freegame_type: {"FR0": 1},
            },
            "scatter_triggers": {},
            "force_wincap": True,
            "force_freegame": False,
        }

        zerowin_condition = {
            "reel_weights": {self.basegame_type: {"BR0": 1}},
            "scatter_triggers": {},
            "force_wincap": False,
            "force_freegame": False,
        }

        self.bet_modes = [
            BetMode(
                name="base",
                cost=1.0,
                rtp=self.rtp,
                max_win=self.wincap,
                auto_close_disabled=False,
                is_feature=True,
                is_buybonus=False,
                distributions=[
                    Distribution(
                        criteria="wincap",
                        quota=0.001,
                        win_criteria=self.wincap,
                        conditions=wincap_condition,
                    ),
                    Distribution(
                        criteria="freegame",
                        quota=0.1,
                        conditions=base_freegame_condition,
                    ),
                    Distribution(
                        criteria="0",
                        quota=0.4,
                        win_criteria=0.0,
                        conditions=zerowin_condition,
                    ),
                    Distribution(
                        criteria="basegame",
                        quota=0.5,
                        conditions=basegame_condition,
                    ),
                ],
            ),
        ]

    def _construct_paylines(self):
        """Construct a 50-line dictionary for a 5x6 board.

        This is a reasonable, symmetric line set suitable for math
        development; exact shapes can be tweaked later without touching
        the core engine.
        """
        lines = {}

        # 1–6: straight horizontals
        for row in range(6):
            idx = row + 1
            lines[idx] = [row] * 5

        # 7–16: shallow V / inverted-V and simple zig-zags using rows 0–5
        patterns = [
            [0, 1, 2, 1, 0],
            [5, 4, 3, 4, 5],
            [1, 0, 1, 2, 3],
            [4, 5, 4, 3, 2],
            [2, 3, 4, 3, 2],
            [3, 2, 1, 2, 3],
            [0, 0, 1, 2, 2],
            [5, 5, 4, 3, 3],
            [1, 2, 3, 2, 1],
            [4, 3, 2, 3, 4],
        ]
        for offset, pattern in enumerate(patterns, start=7):
            lines[offset] = pattern

        # 17–30: more aggressive zig-zags and step patterns
        more_patterns = [
            [0, 1, 1, 1, 0],
            [5, 4, 4, 4, 5],
            [1, 1, 0, 1, 1],
            [4, 4, 5, 4, 4],
            [2, 1, 2, 3, 2],
            [3, 4, 3, 2, 3],
            [0, 1, 0, 1, 2],
            [5, 4, 5, 4, 3],
            [1, 2, 1, 0, 1],
            [4, 3, 4, 5, 4],
            [2, 2, 3, 4, 4],
            [3, 3, 2, 1, 1],
            [0, 1, 2, 3, 4],
            [5, 4, 3, 2, 1],
        ]
        for offset, pattern in enumerate(more_patterns, start=17):
            lines[offset] = pattern

        # 31–50: remaining lines – a mix of high/low bouncing patterns.
        tail_patterns = [
            [0, 2, 4, 2, 0],
            [5, 3, 1, 3, 5],
            [1, 3, 5, 3, 1],
            [4, 2, 0, 2, 4],
            [0, 3, 1, 3, 5],
            [5, 2, 4, 2, 0],
            [1, 4, 2, 4, 1],
            [4, 1, 3, 1, 4],
            [2, 0, 2, 4, 2],
            [3, 5, 3, 1, 3],
            [0, 2, 1, 2, 4],
            [5, 3, 4, 3, 1],
            [1, 3, 2, 3, 5],
            [4, 2, 3, 2, 0],
            [2, 4, 3, 4, 2],
            [3, 1, 2, 1, 3],
            [0, 0, 2, 4, 5],
            [5, 5, 3, 1, 0],
            [1, 1, 3, 5, 4],
            [4, 4, 2, 0, 1],
        ]
        for offset, pattern in enumerate(tail_patterns, start=31):
            lines[offset] = pattern

        return lines
