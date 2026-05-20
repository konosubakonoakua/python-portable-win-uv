#!/usr/bin/env python3

import sys
from pathlib import Path


def main():
    interpreters_dir = Path(sys.executable).parent
    venv_dir = interpreters_dir.parent
    scripts_dir = venv_dir / "Scripts"

    print(f"[INFO] Laundering environment paths at: {venv_dir}")

    cfg_path = venv_dir / "pyvenv.cfg"
    if cfg_path.exists():
        content = cfg_path.read_text(encoding="utf-8")
        lines = []
        for line in content.splitlines():
            if line.strip().startswith("home =") or line.strip().startswith(
                "base-executable ="
            ):
                key = line.split("=")[0].strip()
                lines.append(f"{key} = .")
            else:
                lines.append(line)
        cfg_path.write_text("\n".join(lines), encoding="utf-8")

    abs_path_str = str(venv_dir)
    for file_path in scripts_dir.iterdir():
        if file_path.suffix.lower() in [".bat", ".ps1", ".sh", ".py", ".cfg"]:
            try:
                text = file_path.read_text(encoding="utf-8", errors="ignore")
                if abs_path_str in text:
                    print(
                        f"[PATCH] Removing hardcoded host path from: {file_path.name}"
                    )
                    text = text.replace(abs_path_str, ".")
                    file_path.write_text(text, encoding="utf-8")
            except Exception:
                pass

    print("\n🎉 Done! The environment is now strictly relative and site-isolated.")


if __name__ == "__main__":
    main()
