#!/usr/bin/env python3

import sys
import shutil
import argparse
import configparser
from pathlib import Path
from datetime import datetime


def main():
    parser = argparse.ArgumentParser(
        description="Portable Python Bundler: Clean Root-Launcher Automation Engine with Explicit Logging."
    )
    parser.add_argument("-o", "--output", type=str, help="Custom output ZIP filename.")
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parent.parent
    local_venv = repo_root / ".venv"
    dist_dir = repo_root / "dist"
    staging_dir = repo_root / "staging_build_workspace"

    if not local_venv.exists():
        print(f"[ERROR] Local baseline virtual environment not found at: {local_venv}")
        sys.exit(1)

    zip_filename = (
        f"{args.output.replace('.zip', '')}.zip"
        if args.output
        else f"portable_python_release_{datetime.now().strftime('%Y%m%d_%H%M%S')}.zip"
    )
    final_zip_path = dist_dir / zip_filename

    print("=" * 85)
    print(f"[BUILD] Source Workspace    : {repo_root}")
    print(f"[BUILD] Distribution Target : {final_zip_path}")
    print("=" * 85)

    if staging_dir.exists():
        shutil.rmtree(staging_dir)
    dist_dir.mkdir(exist_ok=True)
    staging_dir.mkdir()

    try:
        # 1. Locate and clone the entire upstream CPython root folder
        real_interpreter_bin = Path(sys._base_executable).parent
        real_python_root = (
            real_interpreter_bin
            if (real_interpreter_bin / "Lib").exists()
            else real_interpreter_bin.parent
        )

        print(
            f"[STAGE 1] Wholesale cloning upstream CPython runtime matrix from:\n   -> {real_python_root.resolve()}"
        )

        for item in real_python_root.iterdir():
            if item.name.lower() == "lib":
                shutil.copytree(
                    item,
                    staging_dir / "Lib",
                    symlinks=False,
                    ignore=shutil.ignore_patterns("__pycache__", "site-packages"),
                )
            elif item.is_dir():
                shutil.copytree(
                    item,
                    staging_dir / item.name,
                    symlinks=False,
                    ignore=shutil.ignore_patterns("__pycache__"),
                )
            elif item.is_file():
                if not item.name.lower().startswith("pip"):
                    shutil.copy2(item, staging_dir / item.name)

        # 2. Merge your local development environment's third-party site-packages layers
        print("[STAGE 1] Merging active development site-packages layers...")
        local_site_packages = local_venv / "Lib" / "site-packages"
        target_site_packages = staging_dir / "Lib" / "site-packages"
        if local_site_packages.exists():
            shutil.copytree(local_site_packages, target_site_packages, symlinks=False)

        # 3. Secure Manifest Discovery: Parse site-packages metadata for accurate entrypoints
        print("[STAGE 2] Scanning site-packages manifests for entry-point launchers...")
        launcher_count = 0
        generated_launchers = []

        if local_site_packages.exists():
            # Scan all .dist-info folders for entry_points.txt files
            for dist_info in local_site_packages.glob("*.dist-info"):
                ep_file = dist_info / "entry_points.txt"
                if ep_file.exists():
                    config = configparser.ConfigParser()
                    try:
                        config.read(ep_file, encoding="utf-8")
                        # We care about console_scripts and gui_scripts sections
                        for section in ["console_scripts", "gui_scripts"]:
                            if section in config.sections():
                                for name, value in config.items(section):
                                    script_name = name.strip()
                                    if script_name.lower() in [
                                        "pip",
                                        "pip3",
                                        "wheel",
                                        "easy_install",
                                    ]:
                                        continue

                                    # Split script location metadata (e.g. module.sub:main)
                                    raw_val = value.split("[")[
                                        0
                                    ].strip()  # Strip out extras/markers if present
                                    module, _, attrs = raw_val.partition(":")
                                    func = attrs if attrs else "main"

                                    bat_file = staging_dir / f"{script_name}.bat"
                                    bat_content = f"""@echo off
REM Standalone runtime redirector bypassing all filesystem translation bugs
"%~dp0python.exe" -c "import sys; from {module} import {func}; sys.exit({func}())" %*
"""
                                    bat_file.write_text(bat_content, encoding="utf-8")

                                    # Track and log package deployment details immediately
                                    print(
                                        f"  [LAUNCHER] Created root tool -> {script_name}.bat ({dist_info.name.split('-')[0]})"
                                    )
                                    generated_launchers.append(f"{script_name}.bat")
                                    launcher_count += 1
                    except Exception as e:
                        print(
                            f"  [WARN] Failed to parse manifest entrypoints for {dist_info.name}: {e}"
                        )

        # 4. Copy application source files
        app_dir = repo_root / "app"
        if app_dir.exists():
            print("[STAGE 1] Bundling user application codebase 'app/'...")
            shutil.copytree(app_dir, staging_dir / "app", symlinks=False)

        # 5. Compress the finalized staging directory layout to release archive
        print(f"\n[STAGE 3] Compressing pristine layout into release package...")
        archive_base = dist_dir / zip_filename.replace(".zip", "")
        shutil.make_archive(str(archive_base), "zip", root_dir=staging_dir)

        # Print the final detailed summary block
        print("=" * 85)
        print("📊 RELEASE BUNDLE SUMMARY LOG")
        print("=" * 85)
        print(f"Total Standalone Runtimes Generated: {launcher_count}")
        if generated_launchers:
            print("Exported Command Scripts:")
            for idx, launcher in enumerate(sorted(generated_launchers), 1):
                print(f"  {idx:02d}. {launcher}")
        print("-" * 85)
        print(f"[SUCCESS] Exported successfully.")
        print(f"   -> {final_zip_path.resolve()}")
        print("=" * 85)

    except Exception as e:
        print(f"[FATAL BUILD ERROR] Deployment packaging failed: {e}")
        sys.exit(1)

    finally:
        if staging_dir.exists():
            shutil.rmtree(staging_dir)


if __name__ == "__main__":
    main()
