"""Main entry-point for generating results for Big Lotus."""

from gamestate import GameState
from game_config import GameConfig
from game_optimization import OptimizationSetup
from optimization_program.run_script import OptimizationExecution
from utils.game_analytics.run_analysis import create_stat_sheet
from utils.rgs_verification import execute_all_tests
from uploads.aws_upload import upload_to_aws
from src.state.run_sims import create_books
from src.write_data.write_configs import generate_configs


if __name__ == "__main__":
    # Simulation / optimization controls
    num_threads = 1
    rust_threads = 20
    batching_size = 50_000
    compression = False
    profiling = False

    # Initial test batch sizes per bet mode (can be increased later)
    num_sim_args = {
        "base": int(1e2),
    }

    # By default, run a small batch of simulations and generate all configs/publish files.
    run_conditions = {
        "run_sims": True,
        "run_optimization": False,
        "run_analysis": False,
        "upload_data": False,
    }
    target_modes = ["base"]

    config = GameConfig()
    gamestate = GameState(config)

    if run_conditions["run_optimization"] or run_conditions["run_analysis"]:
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

    # After simulations (or after optimization), build frontend/backend/math configs
    # and all publishable files (books, lookup tables, manifest/index).
    generate_configs(gamestate)

    if run_conditions["run_optimization"]:
        OptimizationExecution().run_all_modes(config, target_modes, rust_threads)
        generate_configs(gamestate)

    if run_conditions["run_analysis"]:
        # Example: generate a basic stat sheet over optimized lookup tables
        create_stat_sheet(config.game_id)

    if run_conditions["upload_data"]:
        upload_items = {
            "books": True,
            "lookup_tables": True,
            "force_files": True,
            "config_files": True,
        }
        upload_to_aws(
            gamestate,
            target_modes,
            upload_items,
        )
