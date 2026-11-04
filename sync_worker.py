"""Launch sync workers in both Python and packaged desktop builds."""

import os
import subprocess
import sys
import traceback

from config_manager import load_config


WORKER_FLAG = "--sync-worker"


def start_worker(mode, output):
    command = [sys.executable]
    if not getattr(sys, "frozen", False):
        command.append(os.path.join(os.path.dirname(__file__), "gui.py"))
    command.extend([WORKER_FLAG, mode])
    return subprocess.Popen(
        command, stdout=output, stderr=subprocess.STDOUT,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )


def run_worker(mode):
    config = load_config()
    os.makedirs(config.LOGS_DIRECTORY, exist_ok=True)
    path = os.path.join(config.LOGS_DIRECTORY, "worker_console.log")
    with open(path, "a", encoding="utf-8", buffering=1) as output:
        sys.stdout = sys.stderr = output
        try:
            # Keep this import visible to PyInstaller so it bundles the engine.
            from erpnext_sync import infinite_loop, main

            print("Starting sync worker: " + mode, flush=True)
            if mode == "service":
                infinite_loop()
            elif mode in ("manual", "backfill"):
                main(force=True, reset_hikvision_cursor=mode == "backfill")
            else:
                raise ValueError("Unknown sync worker mode: " + mode)
        except Exception:
            traceback.print_exc()
            return 1
    return 0
