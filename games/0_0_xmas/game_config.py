"""Xmas game configuration."""

from src.config.config import Config
from src.config.distributions import Distribution
from src.config.config import BetMode


class GameConfig(Config):
    """Configuration for the Xmas example game."""

    def __init__(self):
        super().__init__()
        self.game_id = "0_0_xmas"
        self.provider_numer = 0
        self.working_name = "xmas"
        # Max win 10_000x
        self.wincap = 10000.0
        self.win_type = "other"
        self.rtp = 0.96
        self.construct_paths()

        # Game Dimensions
        # This is a simple math-only game, we don't use a reel board.
        self.num_reels = 0
        self.num_rows = [0] * self.num_reels

        # No traditional paytable, wins are generated directly from symbol/multiplier sets.
        self.paytable = {}
        self.include_padding = False
        self.special_symbols = {"wild": [], "scatter": [], "multiplier": []}

        # Symbol and multiplier sets (all values are in bet-multipliers)
        self.symbol_values = [
            0.1,
            0.2,
            0.3,
            0.4,
            0.5,
            1.0,
            2.0,
            4.0,
            8.0,
            12.0,
            20.0,
            25.0,
            50.0,
            75.0,
            100.0,
        ]
        self.multiplier_values = [2, 4, 6, 10, 12, 15, 25, 50, 100, 250, 500, 1000]

        # Symbol weight profiles by mode:
        #  - base      : heavier on small symbols
        #  - superbase : more mid-range symbols
        #  - freespins : more high symbols
        self.symbol_weights = {
            "base": {
                0.1: 1,
                0.2: 1,
                0.3: 1,
                0.4: 1,
                0.5: 1,
                1.0: 1,
                2.0: 1,
                4.0: 1,
                8.0: 1,
                12.0: 1,
                20.0: 1,
                25.0: 1,
                50.0: 1,
                75.0: 1,
                100.0: 1,
            },
            "superbase": {
                0.1: 200,
                0.2: 200,
                0.3: 180,
                0.4: 160,
                0.5: 140,
                1.0: 120,
                2.0: 100,
                4.0: 80,
                8.0: 60,
                12.0: 40,
                20.0: 25,
                25.0: 15,
                50.0: 8,
                75.0: 4,
                100.0: 2,
            },
            "freespins": {
                0.1: 80,
                0.2: 80,
                0.3: 80,
                0.4: 80,
                0.5: 80,
                1.0: 80,
                2.0: 80,
                4.0: 70,
                8.0: 60,
                12.0: 50,
                20.0: 40,
                25.0: 30,
                50.0: 20,
                75.0: 15,
                100.0: 10,
            },
        }

        # Multiplier weight profiles by mode:
        #  - base      : very rare high multipliers
        #  - superbase : more frequent mids/highs
        #  - freespins : highest chance for big multipliers
        self.multiplier_weights = {
            "base": {
                # Strong bias towards no effective multiplier (1x)
                1: 500,
                2: 100,
                4: 60,
                6: 40,
                10: 20,
                12: 10,
                15: 5,
                25: 3,
                50: 2,
                100: 1.75,
                250: 1.5,
                500: 1.25,
                1000: 1,
            },
            "superbase": {
                2: 250,
                4: 220,
                6: 180,
                10: 140,
                12: 110,
                15: 80,
                25: 60,
                50: 40,
                100: 20,
                250: 10,
                500: 5,
                1000: 2,
            },
            "freespins": {
                2: 180,
                4: 180,
                6: 170,
                10: 150,
                12: 130,
                15: 110,
                25: 90,
                50: 70,
                100: 50,
                250: 30,
                500: 15,
                1000: 8,
            },
        }

        # Simple freespin parameters (probabilities for triggering/retriggering).
        # These can be tuned later if desired.
        self.base_freespin_chance = 0.005
        self.freespin_retrigger_chance = 0.01

        # Freespin trigger mapping (not used by board logic, but documented here):
        #  - 1x scatter -> +7 freespins from base
        #  - 1x scatter -> +3 freespins during freespins
        self.freespin_triggers = {
            self.basegame_type: {1: 7},
            self.freegame_type: {1: 3},
        }
        self.anticipation_triggers = {
            self.basegame_type: 0,
            self.freegame_type: 0,
        }

        # Bet modes:
        #  - base       : 1x
        #  - superbase  : 10x
        #  - freespins  : 100x (buy bonus)
        #
        # For this simple math game we just use a single generic distribution
        # per bet mode and drive all logic directly in the gamestate.
        base_distribution = Distribution(
            criteria="basegame",
            quota=1.0,
            conditions={
                "reel_weights": {},
                "force_wincap": False,
                "force_freegame": False,
            },
        )

        freespin_buy_distribution = Distribution(
            criteria="freegame",
            quota=1.0,
            conditions={
                "reel_weights": {},
                "force_wincap": False,
                "force_freegame": True,
            },
        )

        self.bet_modes = [
            BetMode(
                name="base",
                cost=1.0,
                rtp=self.rtp,
                max_win=self.wincap,
                auto_close_disabled=False,
                is_feature=True,
                is_buybonus=False,
                distributions=[base_distribution],
            ),
            BetMode(
                name="superbase",
                cost=10.0,
                rtp=self.rtp,
                max_win=self.wincap,
                auto_close_disabled=False,
                is_feature=True,
                is_buybonus=False,
                distributions=[base_distribution],
            ),
            BetMode(
                name="freespins",
                cost=100.0,
                rtp=self.rtp,
                max_win=self.wincap,
                auto_close_disabled=False,
                is_feature=False,
                is_buybonus=True,
                distributions=[freespin_buy_distribution],
            ),
        ]


