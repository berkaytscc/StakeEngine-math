"""Optimization setup for Xmas game."""

from optimization_program.optimization_config import (
    ConstructScaling,
    ConstructParameters,
    ConstructConditions,
    verify_optimization_input,
)


class OptimizationSetup:
    """Configure optimization parameters for Xmas bet modes."""

    def __init__(self, game_config):
        self.game_config = game_config
        target_rtp = float(self.game_config.rtp)

        # Simple segmentation: each bet mode has a single criteria
        # matching its only distribution ("basegame" or "freegame").
        #
        # Match optimization RTP to config.bet_modes RTP.
        # ConstructConditions requires at least two of (rtp, av_win, hr),
        # so we pair rtp=target_rtp with a dummy av_win=target_rtp.
        # Xmas optimization is configured with relatively light parameters so it
        # completes quickly; you can increase these numbers later for production tuning.
        self.game_config.opt_params = {
            "base": {
                "conditions": {
                    "basegame": ConstructConditions(rtp=target_rtp, av_win=target_rtp).return_dict(),
                },
                "scaling": ConstructScaling([]).return_dict(),
                # Extremely reduced parameters for base so optimization completes fast and avoids getting stuck.
                "parameters": ConstructParameters(
                    num_show=10,
                    num_per_fence=100,
                    min_m2m=1.0,
                    max_m2m=10.0,
                    pmb_rtp=1.0,
                    sim_trials=50,
                    test_spins=[50],
                    test_weights=[1.0],
                    score_type="rtp",
                    max_trial_dist=5,
                ).return_dict(),
            },
            "superbase": {
                "conditions": {
                    "basegame": ConstructConditions(rtp=target_rtp, av_win=target_rtp).return_dict(),
                },
                "scaling": ConstructScaling([]).return_dict(),
                "parameters": ConstructParameters(
                    num_show=200,
                    num_per_fence=2000,
                    min_m2m=1.0,
                    max_m2m=10.0,
                    pmb_rtp=1.0,
                    sim_trials=500,
                    test_spins=[50, 100],
                    test_weights=[0.5, 0.5],
                    score_type="rtp",
                ).return_dict(),
            },
            "freespins": {
                "conditions": {
                    "freegame": ConstructConditions(rtp=target_rtp, av_win=target_rtp).return_dict(),
                },
                "scaling": ConstructScaling([]).return_dict(),
                "parameters": ConstructParameters(
                    num_show=200,
                    num_per_fence=2000,
                    min_m2m=1.0,
                    max_m2m=10.0,
                    pmb_rtp=1.0,
                    sim_trials=500,
                    test_spins=[20, 50],
                    test_weights=[0.5, 0.5],
                    score_type="rtp",
                ).return_dict(),
            },
        }

        # Sanity-check that optimization config matches bet_modes/distributions.
        verify_optimization_input(self.game_config, self.game_config.opt_params)


