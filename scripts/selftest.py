from __future__ import annotations

import argparse
import importlib.util
import subprocess
import sys
import tempfile
from pathlib import Path


REQUIRED_REPO_FILES = [
    "README.md",
    "AGENTS.md",
    "bootstrap.py",
    "CLAUDE.md",
    "GEMINI.md",
    ".github/instructions/workflow-routing.instructions.md",
    ".github/agents/corpus-preprocessing.agent.md",
    ".github/agents/corpus-retrieval.agent.md",
    ".cursor/rules/document-preprocess-retrieval.mdc",
    "docs/current-workspace-agent-summary.md",
    "docs/platform-adapters.md",
    "docs/two-agent-methodology.md",
    "docs/setup-and-platforms.md",
    "docs/self-test.md",
    "requirements.txt",
    "scripts/install_platform_adapters.py",
    "scripts/platform_adapter_payload.py",
]

REQUIRED_WORKSPACE_FILES = [
    "Tools/10_Document_Processing/preprocess_document_folder.py",
    "Tools/40_Retrieval/register_database_documents.py",
    "Tools/40_Retrieval/build_chunk_index.py",
    "Tools/40_Retrieval/run_intake_acceptance.py",
    "Tools/40_Retrieval/check_retrieval_health.py",
    ".github/skills/document-intake-retrieval-workflow/scripts/preprocess-folder.py",
]

HELP_COMMANDS = [
    [".github/skills/document-intake-retrieval-workflow/scripts/preprocess-folder.py", "--help"],
    ["Tools/40_Retrieval/register_database_documents.py", "--help"],
    ["Tools/40_Retrieval/build_chunk_index.py", "--help"],
    ["Tools/40_Retrieval/run_intake_acceptance.py", "--help"],
    ["Tools/40_Retrieval/check_retrieval_health.py", "--help"],
]

REPO_HELP_COMMANDS = [
    ["bootstrap.py", "--help"],
    ["scripts/install_platform_adapters.py", "--help"],
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Validate the methodology repo skeleton against the current workspace entrypoints.")
    parser.add_argument("--workspace-root")
    return parser.parse_args()


def print_heading(title: str) -> None:
    print(f"\n=== {title} ===")


def check_exists(root: Path, relative_paths: list[str], label: str) -> list[str]:
    print_heading(label)
    failures: list[str] = []
    for relative_path in relative_paths:
        candidate = root / relative_path
        if candidate.exists():
            print(f"OK   {relative_path}")
        else:
            print(f"FAIL {relative_path}")
            failures.append(relative_path)
    return failures


def validate_frontmatter(agent_path: Path) -> list[str]:
    issues: list[str] = []
    text = agent_path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        issues.append("missing opening frontmatter")
    if "\n---\n" not in text[4:]:
        issues.append("missing closing frontmatter")
    if "name:" not in text:
        issues.append("missing name field")
    if "description:" not in text:
        issues.append("missing description field")
    return issues


def load_module(module_path: Path, module_name: str):
    spec = importlib.util.spec_from_file_location(module_name, module_path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Could not load module: {module_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def resolve_workspace_python(workspace_root: Path) -> str:
    candidates = [
        workspace_root / ".venv" / "Scripts" / "python.exe",
        workspace_root / ".venv" / "bin" / "python",
    ]
    for candidate in candidates:
        if candidate.exists():
            return str(candidate)
    return sys.executable


def validate_adapter_files(repo_root: Path) -> list[str]:
    issues: list[str] = []
    payload_module = load_module(repo_root / "scripts" / "platform_adapter_payload.py", "platform_adapter_payload")
    expected_files = payload_module.build_target_file_map("all")
    print_heading("Adapter file consistency")
    for relative_path, expected_content in expected_files.items():
        actual_path = repo_root / relative_path
        if not actual_path.exists():
            print(f"FAIL {relative_path}: missing")
            issues.append(f"adapter-missing:{relative_path}")
            continue
        actual_content = actual_path.read_text(encoding="utf-8")
        if actual_content != expected_content:
            print(f"FAIL {relative_path}: content drift")
            issues.append(f"adapter-drift:{relative_path}")
            continue
        print(f"OK   {relative_path}")
    return issues


def validate_installer(repo_root: Path) -> list[str]:
    issues: list[str] = []
    payload_module = load_module(repo_root / "scripts" / "platform_adapter_payload.py", "platform_adapter_payload_install")
    expected_files = payload_module.build_target_file_map("all")
    installer_path = repo_root / "scripts" / "install_platform_adapters.py"
    print_heading("Installer smoke test")
    with tempfile.TemporaryDirectory(prefix="methodology-adapters-") as temp_dir:
        target_root = Path(temp_dir)
        completed = subprocess.run(
            [sys.executable, str(installer_path), "--platform", "all", "--target-root", str(target_root)],
            cwd=str(repo_root),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
        if completed.returncode != 0:
            print("FAIL installer command")
            print((completed.stderr or completed.stdout or "command failed").strip())
            return ["installer-command"]
        for relative_path, expected_content in expected_files.items():
            actual_path = target_root / relative_path
            if not actual_path.exists():
                print(f"FAIL {relative_path}: not generated")
                issues.append(f"installer-missing:{relative_path}")
                continue
            actual_content = actual_path.read_text(encoding="utf-8")
            if actual_content != expected_content:
                print(f"FAIL {relative_path}: generated content drift")
                issues.append(f"installer-drift:{relative_path}")
                continue
            print(f"OK   {relative_path}")
    return issues


def run_help_command(workspace_root: Path, command_parts: list[str], python_executable: str) -> str | None:
    script_path = workspace_root / command_parts[0]
    command = [python_executable, str(script_path), *command_parts[1:]]
    completed = subprocess.run(
        command,
        cwd=str(workspace_root),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    if completed.returncode != 0:
        return (completed.stderr or completed.stdout or "command failed").strip()
    return None


def main() -> int:
    args = parse_args()
    repo_root = Path(__file__).resolve().parents[1]
    workspace_root = Path(args.workspace_root).resolve() if args.workspace_root else repo_root.parent
    workspace_python = resolve_workspace_python(workspace_root)
    failures: list[str] = []

    print(f"Methodology repo root: {repo_root}")
    print(f"Workspace root: {workspace_root}")
    print(f"Workspace Python: {workspace_python}")

    failures.extend([f"repo:{item}" for item in check_exists(repo_root, REQUIRED_REPO_FILES, "Repo skeleton")])
    failures.extend([f"workspace:{item}" for item in check_exists(workspace_root, REQUIRED_WORKSPACE_FILES, "Workspace entrypoints")])

    print_heading("Agent frontmatter")
    for relative_path in [
        ".github/agents/corpus-preprocessing.agent.md",
        ".github/agents/corpus-retrieval.agent.md",
    ]:
        issues = validate_frontmatter(repo_root / relative_path)
        if issues:
            print(f"FAIL {relative_path}: {', '.join(issues)}")
            failures.append(f"frontmatter:{relative_path}")
        else:
            print(f"OK   {relative_path}")

    failures.extend(validate_adapter_files(repo_root))
    failures.extend(validate_installer(repo_root))

    print_heading("Help commands")
    for command_parts in HELP_COMMANDS:
        error = run_help_command(workspace_root, command_parts, workspace_python)
        label = " ".join(command_parts)
        if error:
            print(f"FAIL {label}")
            print(error)
            failures.append(f"help:{command_parts[0]}")
        else:
            print(f"OK   {label}")

    print_heading("Repo script help commands")
    for command_parts in REPO_HELP_COMMANDS:
        error = run_help_command(repo_root, command_parts, sys.executable)
        label = " ".join(command_parts)
        if error:
            print(f"FAIL {label}")
            print(error)
            failures.append(f"repo-help:{command_parts[0]}")
        else:
            print(f"OK   {label}")

    print_heading("Summary")
    if failures:
        print(f"FAILED with {len(failures)} issue(s).")
        for failure in failures:
            print(f"- {failure}")
        return 1

    print("ALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())