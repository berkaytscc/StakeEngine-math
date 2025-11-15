import json
import toml
import subprocess
import os
import time
from src.config.paths import PATH_TO_GAMES, SETUP_PATH, OPTIMIZATION_PATH, PROJECT_PATH


class OptimizationExecution:
    """Handles execution of Rust optimization algorithm from python."""

    @staticmethod
    def load_math_config(filename: str) -> dict:
        """Load optimization parameter config file."""
        with open(filename, "r", encoding="UTF-8") as f:
            data = json.load(f)
        return data

    @staticmethod
    def run_opt_single_mode(game_config, mode, threads):
        """Create setup txt file for a single mode and run Rust executable binary."""
        os.chdir(PROJECT_PATH)
        filename = os.path.join(PATH_TO_GAMES, game_config.game_id, "library", "configs", "math_config.json")
        opt_config = OptimizationExecution.load_math_config(filename)

        opt_config = game_config.opt_params
        params = None
        for idx, obj in opt_config.items():
            if idx == mode:
                params = obj["parameters"]
        params["game_name"] = game_config.game_id
        params["path_to_games"] = "../games/"
        params["run_1000_batch"] = False
        params["bet_type"] = mode
        params["threads_for_fence_construction"] = threads
        params["threads_for_show_construction"] = threads

        assert params is not None, "Could not load optimization parameters."

        # Lightweight logging so we can trace optimization behaviour.
        print(
            f"[OPT] Preparing mode='{mode}' "
            f"(num_show_pigs={params.get('num_show_pigs')}, "
            f"num_pigs_per_fence={params.get('num_pigs_per_fence')}, "
            f"simulation_trials={params.get('simulation_trials')}, "
            f"threads={threads})",
            flush=True,
        )

        with open(SETUP_PATH, "w", encoding="UTF-8") as f:
            toml.dump(params, f)

        start_time = time.time()
        print(f"[OPT] Starting Rust optimization for mode='{mode}'", flush=True)
        OptimizationExecution.run_rust_script()
        elapsed = time.time() - start_time
        print(f"[OPT] Finished Rust optimization for mode='{mode}' in {elapsed:.1f}s", flush=True)

    @staticmethod
    def run_all_modes(game_config, modes_to_run, rust_threads):
        """Loop through all game modes to run"""
        print(f"[OPT] Running optimization for modes: {modes_to_run}", flush=True)
        for mode in modes_to_run:
            OptimizationExecution.run_opt_single_mode(game_config, mode, rust_threads)

    @staticmethod
    def run_rust_script():
        """Run compiled binary and pip results to terminal."""
        cargo_bin_path = os.path.join(os.path.expanduser("~"), ".cargo", "bin")
        updated_path = cargo_bin_path + os.pathsep + os.environ.get("PATH", "")
        print(f"[OPT] Invoking Rust optimizer in '{OPTIMIZATION_PATH}'", flush=True)

        # Prefer running pre-built binary directly to avoid Cargo file-lock issues.
        bin_name = "PigFarmRust" + (".exe" if os.name == "nt" else "")
        binary_path = os.path.join(OPTIMIZATION_PATH, "target", "release", bin_name)
        if os.path.exists(binary_path):
            cmd = [binary_path]
            print(f"[OPT] Using compiled binary: {binary_path}", flush=True)
        else:
            # To avoid Cargo file-lock issues from here, we *do not* call `cargo run`.
            # Instead we ask the user to build once manually.
            print(
                "[OPT] Compiled binary not found.\n"
                "      Please build the optimizer once with:\n"
                "        cd optimization_program && cargo build --release\n"
                "      Then re-run the math run script.",
                flush=True,
            )
            return

        # Stream Rust stdout/stderr live so long-running optimizations show progress.
        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            cwd=OPTIMIZATION_PATH,
            env={**os.environ, "PATH": updated_path},
        )

        assert process.stdout is not None  # for type checkers
        try:
            for line in process.stdout:
                # Prefix Rust logs so they are easy to spot.
                print(f"[RUST] {line}", end="", flush=True)
        except KeyboardInterrupt:
            # Allow user to Ctrl+C out of a long optimization.
            process.terminate()
            print("\n[OPT] Rust optimization interrupted by user.", flush=True)
            return

        retcode = process.wait()
        if retcode != 0:
            print(f"[OPT] Rust optimizer exited with code {retcode}.", flush=True)
