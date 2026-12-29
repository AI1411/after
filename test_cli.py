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
    import runpy
    from unittest.mock import patch

    mod = runpy.run_path(str(exe))
    with patch.object(sys, "argv", ["after", "--", "touch", "should-not-run"]):
        with patch.dict(
            mod["main"].__globals__,
            scan=lambda: (_ for _ in ()).throw(OSError("unreadable")),
        ):
            assert mod["main"]() == 125 and not Path("should-not-run").exists()
        from unittest.mock import Mock

        with patch.dict(
            mod["main"].__globals__, scan=Mock(side_effect=[{}, OSError("unreadable")])
        ):
            assert mod["main"]() == 125 and Path("should-not-run").exists()
print("CLI checks passed")
