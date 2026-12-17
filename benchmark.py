import subprocess, sys, time

APP_CMD = [sys.executable, "-m", "uvicorn", "app:app", "--port", "8000"]  # change app:app to your target
PROFILER_CMD = ["tachyon", "attach", "{pid}"]  # TODO: use Amey's real CLI command
HOST = "http://127.0.0.1:8000"
USERS, SPAWN_RATE, DURATION = "20", "5", "60s"

def run(label, profiled):
    app = subprocess.Popen(APP_CMD)
    time.sleep(3)  # let the app start
    prof = None
    if profiled:
        prof = subprocess.Popen([a.format(pid=app.pid) for a in PROFILER_CMD])
        time.sleep(2)
    subprocess.run([
        sys.executable, "-m", "locust", "-f", "locustfile.py",
        "--headless", "-u", USERS, "-r", SPAWN_RATE, "-t", DURATION,
        "--host", HOST, "--csv", f"results_{label}",
    ], check=True)
    if prof:
        prof.terminate()
    app.terminate()
    app.wait()

if __name__ == "__main__":
    run("baseline", profiled=False)
    run("profiled", profiled=True)
