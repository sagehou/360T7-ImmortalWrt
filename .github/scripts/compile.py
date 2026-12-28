"""Run the existing OpenWrt make retries and sample the runner every five minutes."""
import os
from pathlib import Path
import subprocess
import time


def snapshot():
    print(time.strftime("\n=== %F %T %Z ==="), flush=True)
    # Only report process names, never arguments or environment values.
    for command in (["vmstat", "-w", "1", "2"], ["free", "-h"], ["df", "-h", "."]):
        try:
            subprocess.run(command, timeout=10, check=True)
        except (OSError, subprocess.SubprocessError) as exc:
            print(f"Monitoring warning: {exc}", flush=True)
    try:
        rows = subprocess.check_output(
            ["ps", "-eo", "pid,comm,etime,pcpu,pmem", "--sort=-pcpu"],
            text=True, timeout=10,
        )
        print("\n".join(rows.splitlines()[:11]), flush=True)
    except (OSError, subprocess.SubprocessError) as exc:
        print(f"Monitoring warning: {exc}", flush=True)


def compile_firmware():
    start = time.monotonic()
    jobs = subprocess.check_output(["nproc"], text=True).strip()
    attempts = []
    for flags in ([f"-j{jobs}"], ["-j1"], ["-j1", "V=s"]):
        command = ["make", *flags]
        label = " ".join(command)
        print(f"Starting {label}", flush=True)
        before = time.monotonic()
        with subprocess.Popen(command) as process:
            while True:
                snapshot()
                try:
                    status = process.wait(timeout=300)
                    break
                except subprocess.TimeoutExpired:
                    pass
        elapsed = round(time.monotonic() - before)
        print(f"{label} finished in {elapsed}s (exit {status})", flush=True)
        attempts.append(f"| `{label}` | {elapsed} | {status} |")
        if status == 0:
            break

    total = round(time.monotonic() - start)
    variant = os.environ["VARIANT"]
    report = [
        f"### {variant} · 固件编译用时 {total // 60} 分 {total % 60} 秒",
        "",
        "| 编译命令 | 秒 | 退出码 |",
        "| --- | ---: | ---: |",
        *attempts,
        "",
    ]
    with Path(os.environ["GITHUB_STEP_SUMMARY"]).open("a") as summary:
        print("\n".join(report), file=summary)
    return status


if __name__ == "__main__":
    raise SystemExit(compile_firmware())
