#!/usr/bin/env python3
"""Report AMD GPU temperatures for Waybar."""

import json
from pathlib import Path


def read_gpu_temperatures():
    for hwmon in Path("/sys/class/hwmon").glob("hwmon*"):
        try:
            if (hwmon / "name").read_text().strip() != "amdgpu":
                continue
        except OSError:
            continue

        temperatures = {}
        for label_file in hwmon.glob("temp*_label"):
            try:
                label = label_file.read_text().strip().lower()
                value = int(label_file.with_name(label_file.name.removesuffix("_label") + "_input").read_text().strip())
            except (OSError, ValueError):
                continue
            temperatures[label] = value / 1000
        if temperatures:
            return temperatures
    return {}


def main():
    temperatures = read_gpu_temperatures()
    labels = {
        "edge": "GPU (borda)",
        "junction": "GPU (ponto mais quente)",
        "mem": "Memória da GPU",
    }
    lines = [
        f"{labels.get(name, name)}: {value:.0f}°C"
        for name, value in temperatures.items()
    ]
    edge = temperatures.get("edge")
    result = {
        "text": f"󰢮 {edge:.0f}°C" if edge is not None else "󰢮 N/A",
        "tooltip": "\n".join(lines) if lines else "Sensores da GPU indisponíveis",
        "class": "gpu",
    }
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
