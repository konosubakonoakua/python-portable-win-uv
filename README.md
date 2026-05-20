# Standalone Portable Python Environment Generator

An enterprise-grade, high-isolation build pipeline designed to transform a local active `uv` virtual environment into a **100% self-contained, flattened, standalone Windows Python distribution (Zero-Dependency)** for remote deployment.

This framework is structurally hardened to bypass Windows sandbox isolation limits, **Windows Sandbox container accounts (`WDAGUtilityAccount`)**, virtual hypervisor shared drives (`vmshared` network mounts), and offline bare-metal target stations. It fully eliminates symlink breakages, `uv-trampoline` path deadlock panics (`os error 2`), and terminal formatting crashes.

---

## 🛠️ Architectural Design Advantages

1. **Wholesale Core Cloning Engine**: Instead of guessing file bindings or cherry-picking standalone `.dll` assets, this framework tracks `sys._base_executable` to capture and deeply clone the entire upstream official CPython workspace directory root. This guarantees that asset trees like `tcl/` (essential for `tkinter` frameworks), `include/`, and `DLLs/` remain perfectly intact.
2. **Flattened Folder Layout Topology**: Completely bypasses the fragile `.venv/Scripts/` nested subdirectory pattern. The built target flattens the native execution core (`python.exe`), the runtime Standard Library (`Lib/`), underlying binary extensions (`DLLs/`), and your merged third-party packages (`site-packages/`) directly into the root workspace folder.
3. **Deterministic Search Landmark Initialization**: Because `Lib/os.py` sits natively right below the root directory, and the local profile tracking file `pyvenv.cfg` is intentionally omitted during compilation, the booted CPython engine automatically binds its `sys.prefix` and `sys.base_prefix` straight to the current extracted runtime directory. This cleanly severs all ties to host machine file paths (e.g., `AppData/Roaming/uv/...`).
4. **Plain-Text, Sandbox-Proof Launcher Matrix**: The compilation engine automatically scans registered entry point metadata manifests across your third-party tools and builds explicit, plain-text `.bat` wrappers (e.g., `pyserial-ports.bat`, `jupyter-lab.bat`) right in the package root. This bypasses security execution policy blocks and memory alignment faults common when spawning binary proxy wrappers inside sandboxed or network filesystems.

---

## 📂 Repository Workspace Blueprint

```text
uvpython312/                      # Your local development workspace root
├── config/
│   └── requirements.txt         # Baseline third-party dependencies list
├── scripts/
│   └── build_release.py         # Wholesale runtime core cloner and bundler pipeline
├── app/
│   └── hello.py                 # Application source / Sandbox health-check smoke test
│
└── dist/                        # Production compiled package area
    └── hardware_control_env.zip # Pure standalone runtime deployment payload

```

---

## 🏃‍♂️ Production Operation Workflow Guide

### 1. Host Machine Compilation Stage

Execute the assembly pipeline script from your local master workstation using your active virtual environment Python interpreter:

```powershell
.\.venv\Scripts\python.exe ./scripts/build_release.py --output hardware_control_env

```

Once completed, the clean payload bundle will be exported to the project's local `dist/` directory as `hardware_control_env.zip`.

### 2. Remote Machine Deployment Stage

Transfer and extract the `hardware_control_env.zip` payload file onto your target client workstation (such as a secure virtual machine shared directory layer, or a clean Windows Sandbox container desktop block: `C:\Users\WDAGUtilityAccount\Desktop\hardware_control_env`).

### 3. Execution & Verification Stage

Open a command shell window (either CMD or PowerShell) directly inside the unzipped root directory, and execute the automated self-test app script against the native standalone engine core:

```powershell
.\python.exe app\hello.py

```

**🖥️ Expected Console Output:**

```text
==================================================
🚀 Standalone Portable Python Verification Engine
==================================================
Python Version  : 3.12.13
Runtime Prefix  : C:\Users\WDAGUtilityAccount\Desktop\hardware_control_env
Graphics Engine : Tcl/Tk Graphics Engine: COMPLETE
Hardware Engine : Serial Communications (pyserial): READY
==================================================
🎉 Status: 100% Self-Contained and Operational!
==================================================

```

### 4. Running Your Embedded Tools

You can call individual command-line tool launchers directly out of the extracted directory root folder, passing arguments straight to them without needing global routing scripts or virtual env activation commands:

```powershell
# Run the serial tracking utility directly out of the root folder
.\pyserial-ports.bat

# Launch a Jupyter Lab session with full local Tcl/Tk graphics compatibility
.\jupyter-lab.bat

```
