"""Stand-in for tiza.draw: makes a plain clip fast, logs the call, and misbehaves on request."""

import json
import subprocess
import sys
import time
from pathlib import Path

job = json.loads(Path(sys.argv[1]).read_text())
scene = Path(job["scene"])
code = scene.read_text()
with open(scene.parent.parent / "drawn.txt", "a") as log:
    log.write(scene.stem + "\n")
if "HANG" in code:
    time.sleep(60)
if "HALF" in code:
    Path(job["clip"]).write_bytes(b"half a clip")
    sys.exit(1)
if "CRASH" in code:
    sys.exit(139)
if "FAIL" in code:
    sys.exit("NameError: name 'circulo' is not defined")
seconds = job["timeline"]["duration"]
size = f"color=c=navy:s=320x180:r={job['fps']}:d={seconds}"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", size, "-c:v", job["codec"], job["clip"]], check=True)
Path(job["report"]).write_text(json.dumps(["`a` is 0.5 s late"] if "LATE" in code else []))
