from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Create or reuse a local virtual environment, install methodology dependencies, and optionally run the repository self-test."
    )
    parser.add_argument(
        "--venv-dir",
        default=".venv",
        help="Virtual environment directory, relative to the repository root unless absolute.",
    )
    parser.add_argument(
        "--python-exe",
        default=sys.executable,
        help="Base Python interpreter used to create the virtual environment.",
    )
    parser.add_argument(
        "--skip-pip-upgrade",
        action="store_true",
        help="Skip upgrading pip inside the target virtual environment.",
    )
    parser.add_argument(
        "--skip-install",
        action="store_true",
        help="Skip installing dependencies from requirements.txt.",
    )
    parser.add_argument(
        "--run-selftest",
        action="store_true",
        help="Run scripts/selftest.py after dependency installation.",
    )
    parser.add_argument(
        "--workspace-root",
        help="Workspace root passed through to scripts/selftest.py when --run-selftest is used.",
    )
    return parser.parse_args()


def resolve_repo_root() -> Path:
    return Path(__file__).resolve().parent


def resolve_base_python(python_arg: str) -> Path:
    candidate = Path(python_arg)
    if candidate.exists():
        return candidate.resolve()
    discovered = shutil.which(python_arg)
    if discovered:
        return Path(discovered).resolve()
    return candidate.resolve()


def resolve_venv_dir(repo_root: Path, venv_arg: str) -> Path:
    candidate = Path(venv_arg)
    if candidate.is_absolute():
        return candidate
    return repo_root / candidate


def resolve_venv_python(venv_dir: Path) -> Path:
    candidates = [
        venv_dir / "Scripts" / "python.exe",
        venv_dir / "bin" / "python",
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate
    if sys.platform.startswith("win"):
        return candidates[0]
    return candidates[1]


def run_command(command: list[str], cwd: Path) -> None:
    print(f"$ {' '.join(command)}")
    completed = subprocess.run(command, cwd=str(cwd), check=False)
    if completed.returncode != 0:
        raise SystemExit(completed.returncode)


def ensure_venv(repo_root: Path, base_python: Path, venv_dir: Path) -> Path:
    venv_python = resolve_venv_python(venv_dir)
    if venv_python.exists():
        print(f"Reusing virtual environment: {venv_dir}")
        return venv_python
    if not base_python.exists():
        raise SystemExit(f"Base Python interpreter not found: {base_python}")
    print(f"Creating virtual environment: {venv_dir}")
    venv_dir.parent.mkdir(parents=True, exist_ok=True)
    run_command([str(base_python), "-m", "venv", str(venv_dir)], cwd=repo_root)
    if not venv_python.exists():
        raise SystemExit(f"Virtual environment was created but interpreter was not found: {venv_python}")
    return venv_python


def maybe_upgrade_pip(repo_root: Path, venv_python: Path, skip_pip_upgrade: bool) -> None:
    if skip_pip_upgrade:
        print("Skipping pip upgrade")
        return
    run_command([str(venv_python), "-m", "pip", "install", "--upgrade", "pip"], cwd=repo_root)


def maybe_install_requirements(repo_root: Path, venv_python: Path, skip_install: bool) -> None:
    if skip_install:
        print("Skipping dependency installation")
        return
    requirements_path = repo_root / "requirements.txt"
    run_command([str(venv_python), "-m", "pip", "install", "-r", str(requirements_path)], cwd=repo_root)


def maybe_run_selftest(repo_root: Path, venv_python: Path, workspace_root: str | None, run_selftest: bool) -> None:
    if not run_selftest:
        return
    command = [str(venv_python), str(repo_root / "scripts" / "selftest.py")]
    if workspace_root:
        command.extend(["--workspace-root", workspace_root])
    run_command(command, cwd=repo_root)


def print_next_steps(venv_python: Path) -> None:
    print("\nBootstrap complete.")
    print(f"Virtual environment Python: {venv_python}")
    print("Next commands:")
    print(f"- {venv_python} scripts/selftest.py")
    print(f"- {venv_python} scripts/install_platform_adapters.py --platform all --target-root /path/to/target-repo")


def main() -> int:
    args = parse_args()
    repo_root = resolve_repo_root()
    base_python = resolve_base_python(args.python_exe)
    venv_dir = resolve_venv_dir(repo_root, args.venv_dir).resolve()

    if not base_python.exists():
        raise SystemExit(f"Python interpreter not found: {base_python}")

    venv_python = ensure_venv(repo_root, base_python, venv_dir)
    maybe_upgrade_pip(repo_root, venv_python, args.skip_pip_upgrade)
    maybe_install_requirements(repo_root, venv_python, args.skip_install)
    maybe_run_selftest(repo_root, venv_python, args.workspace_root, args.run_selftest)
    print_next_steps(venv_python)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())