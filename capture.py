"""Capture baseline and slowdown snapshots with identical settings (Windows).

Usage (PowerShell as administrator, in the project folder):
    py -3.15 capture.py BASELINE_ID SLOWDOWN_ID
"""
import subprocess
import sys
import time

APP = "main:app"  # change to match your app
PORT = 8000
USERS, SPAWN_RATE = 20, 5
LOAD_SECONDS, WARMUP_SECONDS, SAMPLE_SECONDS = 90, 10, 60
SAMPLING_RATE = "1khz"


def server_pid():
    """Return the PID listening on PORT, or None."""
    out = subprocess.run(["netstat", "-ano"], capture_output=True, text=True).stdout
    for line in out.splitlines():
        parts = line.split()
        if len(parts) == 5 and parts[3] == "LISTENING" and parts[1].endswith(f":{PORT}"):
            return parts[4]
    return None


def stop(proc):
    """Stop a process and its children."""
    subprocess.run(["taskkill", "/T", "/F", "/PID", str(proc.pid)], capture_output=True)
    proc.wait()


def capture(commit, output):
    subprocess.run(["git", "checkout", commit], check=True)
    if server_pid():
        sys.exit(f"Port {PORT} is busy. Stop the old server first.")

    server = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", APP, "--port", str(PORT)]
    )
    load = None
    try:
        for _ in range(30):
            pid = server_pid()
            if pid:
                break
            time.sleep(1)
        else:
            sys.exit("Server did not start. Check APP and the errors above.")

        load = subprocess.Popen(
            [sys.executable, "-m", "locust", "-f", "locustfile.py", "--headless",
             "-u", str(USERS), "-r", str(SPAWN_RATE), "-t", f"{LOAD_SECONDS}s",
             "--host", f"http://127.0.0.1:{PORT}"]
        )
        time.sleep(WARMUP_SECONDS)

        subprocess.run(
            [sys.executable, "-m", "profiling.sampling", "attach",
             "-a", "--mode=cpu", "-r", SAMPLING_RATE, "-d", str(SAMPLE_SECONDS),
             "--collapsed", "-o", output, pid],
            check=True,
        )
        load.wait()
    finally:
        if load and load.poll() is None:
            stop(load)
        stop(server)
        time.sleep(3)  # let the port free up
    print(f"Saved {output}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    baseline, slowdown = sys.argv[1], sys.argv[2]
    capture(baseline, "baseline.folded")
    capture(baseline, "baseline2.folded")  # for the noise check
    capture(slowdown, "candidate.folded")
