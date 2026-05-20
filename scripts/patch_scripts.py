#!/usr/bin/env python3

import sys
import argparse
from pathlib import Path
from importlib.metadata import entry_points


def main():
    parser = argparse.ArgumentParser(
        description="patch_scripts: Enterprise CLI Tool to localize and fortify Windows Python entry-point launchers."
    )
    parser.add_argument(
        "-d", "--directory", type=Path, help="Explicit path to venv 'Scripts'."
    )
    mode_group = parser.add_mutually_exclusive_group(required=True)
    mode_group.add_argument("--inspect", action="store_true")
    mode_group.add_argument("--patch", action="store_true")
    parser.add_argument("--clean-exe", action="store_true")
    args = parser.parse_args()

    target_dir = args.directory if args.directory else Path("./.venv/Scripts")
    if not target_dir.exists():
        print(f"[ERROR] Target Scripts directory not found: {target_dir}")
        sys.exit(1)

    print("=" * 85)
    print(f"[DIR] Target Directory : {target_dir.resolve()}")
    print(f"[MODE] Execution Mode  : {'PATCH' if args.patch else 'INSPECT'}")
    print("=" * 85)

    if args.patch:
        cfg_path = target_dir.parent / "pyvenv.cfg"
        if cfg_path.exists():
            content = cfg_path.read_text(encoding="utf-8")
            lines = [
                line if not line.strip().startswith("home =") else "home = ."
                for line in content.splitlines()
            ]
            cfg_path.write_text("\n".join(lines), encoding="utf-8")
            print(
                "[PATCH] pyvenv.cfg successfully decoupled to relative home alignment."
            )

    ep = entry_points()
    groups = ["console_scripts", "gui_scripts"]
    action_count = 0
    exe_removed_count = 0

    for group in groups:
        scripts = (
            ep.select(group=group)
            if sys.version_info[:2] >= (3, 10)
            else ep.get(group, [])
        )
        for script in scripts:
            exe_file = target_dir / f"{script.name}.exe"
            bat_file = target_dir / f"{script.name}.bat"

            if args.inspect:
                print(f"[FOUND] {script.name:<25} -> Bound to: {script.value}")
                action_count += 1
            elif args.patch:
                if args.clean_exe and exe_file.exists():
                    try:
                        exe_file.unlink()
                        exe_removed_count += 1
                    except Exception as e:
                        print(f"  [WARN] Access denied on {exe_file.name}: {e}")

                module, _, attrs = script.value.partition(":")
                func = attrs if attrs else "main"

                bat_content = f"""@echo off
REM Plain-text portable wrapper bypassing network/VM-shared filesystem bugs
"%~dp0python.exe" -c "import sys; from {module} import {func}; sys.exit({func}())" %*
"""
                bat_file.write_text(bat_content, encoding="utf-8")
                action_count += 1

    print("=" * 85)
    print(
        f"[SUMMARY] Processed {action_count} entrypoints. Cleared {exe_removed_count} binaries."
    )
    print("=" * 85)


if __name__ == "__main__":
    main()
