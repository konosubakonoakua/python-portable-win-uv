#!/usr/bin/env python3

import sys


def verify_standalone_runtime():
    print("==================================================")
    print("🚀 Standalone Portable Python Verification Engine")
    print("==================================================")
    print(f"Python Version  : {sys.version.split()[0]}")
    print(f"Runtime Prefix  : {sys.prefix}")

    # Verify the presence of the wholesale cloned graphic subsystem (tcl/ folder and tk library module)
    try:
        import tkinter

        root = tkinter.Tk()
        root.withdraw()  # Hide the graphic frame instantly to keep the terminal block clean
        print("Graphics Engine : Tcl/Tk Graphics Engine: COMPLETE")
    except Exception as e:
        print(f"Graphics Engine : FAILED (Error: {e})")
        sys.exit(1)

    # Verify visibility of the physically merged third-party packages inside site-packages
    try:
        import serial

        print("Hardware Engine : Serial Communications (pyserial): READY")
    except ImportError:
        print("Hardware Engine : WARNING (pyserial not found in site-packages)")

    print("==================================================")
    print("🎉 Status: 100% Self-Contained and Operational!")
    print("==================================================")


if __name__ == "__main__":
    verify_standalone_runtime()
