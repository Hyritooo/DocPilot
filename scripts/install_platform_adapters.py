from __future__ import annotations

import argparse
import sys
from pathlib import Path

from platform_adapter_payload import (
    build_target_file_map,
    get_supported_platforms,
    is_managed_content,
    resolve_target_path,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Install or export repo-local platform adapter files for the document preprocess and retrieval methodology."
    )
    parser.add_argument("--platform", default="all", help="Target platform name. Use --list-platforms to see supported values.")
    parser.add_argument("--target-root", default=str(Path.cwd()), help="Directory where the adapter files should be written.")
    parser.add_argument("--force", action="store_true", help="Overwrite existing files even if they are not marked as managed by this methodology.")
    parser.add_argument("--dry-run", action="store_true", help="Print what would be written without changing files.")
    parser.add_argument("--list-platforms", action="store_true", help="Print the supported platform values and exit.")
    return parser.parse_args()


def write_file(path: Path, content: str, *, force: bool, dry_run: bool) -> str:
    if path.exists():
        existing = path.read_text(encoding="utf-8", errors="replace")
        if existing == content:
            return "unchanged"
        if not force and not is_managed_content(existing):
            raise FileExistsError(
                f"Refusing to overwrite unmanaged file: {path}. Use --force if you want to replace it."
            )
    if dry_run:
        return "would-write"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return "written"


def main() -> int:
    args = parse_args()
    supported_platforms = get_supported_platforms()
    if args.list_platforms:
        for platform in supported_platforms:
            print(platform)
        return 0
    if args.platform not in supported_platforms:
        print(f"Unsupported platform: {args.platform}", file=sys.stderr)
        print("Supported values:", file=sys.stderr)
        for platform in supported_platforms:
            print(f"- {platform}", file=sys.stderr)
        return 2

    target_root = Path(args.target_root).resolve()
    target_file_map = build_target_file_map(args.platform)
    print(f"Target root: {target_root}")
    print(f"Platform: {args.platform}")
    for relative_path, content in sorted(target_file_map.items()):
        target_path = resolve_target_path(target_root, relative_path)
        status = write_file(target_path, content, force=args.force, dry_run=args.dry_run)
        print(f"{status:>11}  {relative_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())