import fcntl
import os
from pathlib import Path

runtime = Path(__file__).resolve().parent / "runtime"
runtime.mkdir(exist_ok=True)

def acquire(role):
    lock = (runtime / f"{role}.lock").open("a+")

    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        lock.close()
        raise SystemExit(f"{role.upper()} // ALREADY RUNNING")

    lock.seek(0)
    lock.truncate()
    lock.write(str(os.getpid()))
    lock.flush()

    return lock
