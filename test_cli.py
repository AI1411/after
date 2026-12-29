import os
import subprocess as sp
import sys
import tempfile
from pathlib import Path

exe = Path(__file__).resolve().with_name("after")


def run(*args, code=0, **opts):
    p = sp.run([exe, *args], capture_output=True, text=True, timeout=10, **opts)
    assert p.returncode == code, (p.returncode, p.stdout, p.stderr)
    return p.stdout + p.stderr


with tempfile.TemporaryDirectory() as d:
    os.chdir(d)
    Path("loop").symlink_to(".")
    Path("old").write_bytes(bytes(300 * 1024))
    Path("x").write_text("a")
    s = run(
        "--",
        sys.executable,
        "-c",
        "import os;os.unlink('old');open('new file','wb').write(bytes(341*1024));open('x','w').write('b');exit(7)",
        code=7,
    )
    assert "+41984 B" in s and "~ x" in s and "- old" in s
    run("--", code=2)
    run("--", "/missing-command", code=127)
    assert "0 modified" in run("--", "touch", "x")
    assert "1 added" in run("--", "touch", "a b")
print("CLI checks passed")
