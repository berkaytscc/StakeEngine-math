"""Main file for generating results and running optimization for Xmas game."""

from gamestate import GameState
from game_config import GameConfig
from game_optimization import OptimizationSetup
from optimization_program.run_script import OptimizationExecution
from src.state.run_sims import create_books
from src.write_data.write_configs import generate_configs


if __name__ == "__main__":

    num_threads = 10
    rust_threads = 8
    batching_size = 50000
    compression = True
    profiling = False

    # Number of simulations per bet mode
    num_sim_args = {
        "base": int(1e6),
        "superbase": int(1e6),
        "freespins": int(1e6),
    }

    run_conditions = {
        "run_sims": True,
        "run_optimization": True
    }
    target_modes = ["base", "superbase", "freespins"]

    config = GameConfig()
    gamestate = GameState(config)

    if run_conditions["run_optimization"]:
        optimization_setup_class = OptimizationSetup(config)

    if run_conditions["run_sims"]:
        create_books(
            gamestate,
            config,
            num_sim_args,
            batching_size,
            num_threads,
            compression,
            profiling,
        )

    generate_configs(gamestate)

    if run_conditions["run_optimization"]:
        OptimizationExecution().run_all_modes(config, target_modes, rust_threads)
        generate_configs(gamestate)

