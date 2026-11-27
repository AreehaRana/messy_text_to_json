"""Run every file in samples/ through extract.py and save outputs/ (stdout) and
outputs/*.err (stderr logs)."""
import subprocess
from pathlib import Path

root = Path(__file__).parent
out = root / "outputs"
out.mkdir(exist_ok=True)
for f in sorted((root / "samples").glob("*.txt")):
    p = subprocess.run(
        ["uv", "run", "extract.py", f.read_text(encoding="utf-8")],
        capture_output=True, text=True, cwd=root,
    )
    (out / f"{f.stem}.json").write_text(p.stdout, encoding="utf-8")
    (out / f"{f.stem}.err").write_text(p.stderr, encoding="utf-8")
    print(f"{f.name}: exit {p.returncode}")
