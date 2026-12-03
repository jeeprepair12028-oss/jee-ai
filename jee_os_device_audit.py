print("Hello JEE OS")
import os
import sys
import json
import platform
import subprocess
import shutil
from pathlib import Path
from datetime import datetime

def run(cmd):
    try:
        p = subprocess.run(
            cmd, shell=True, capture_output=True,
            text=True, timeout=10
        )
        return (p.stdout or p.stderr).strip()
    except Exception as e:
        return str(e)

report = {
    "audit_time": datetime.now().isoformat(),
    "os": platform.platform(),
    "architecture": platform.machine(),
    "python": sys.version,
    "cpu": run("lscpu"),
    "ram": run("free -h"),
    "disk": run("df -h"),
    "block_devices": run("lsblk -o NAME,SIZE,TYPE"),
    "gpu": run("lspci | grep -Ei 'VGA|3D|Display'"),
    "nvidia": run("nvidia-smi"),
    "development_tools": {
        x: shutil.which(x) for x in [
            "python3", "git", "node", "npm",
            "code", "ollama", "docker"
        ]
    },
    "virtualization": run(
        "systemd-detect-virt 2>/dev/null || echo Unknown"
    ),
    "kernel": run("uname -a"),
    "internet_dns": run("getent hosts huggingface.co")
}

output = Path.home() / "jee_os_device_report.json"
output.write_text(json.dumps(report, indent=2))

print(json.dumps(report, indent=2))
print("\nREPORT SAVED:", output)
