#!/usr/bin/env python3
"""Offline fixture test for scripts/sync_release.py + ruby -c syntax check on Formula/xu.rb."""
from __future__ import annotations

import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sync_release as sr  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def fake_sha(label: str) -> str:
    return hashlib.sha256(label.encode("utf-8")).hexdigest()


def ruby_check(path: Path) -> None:
    subprocess.run(["ruby", "-c", str(path)], check=True, capture_output=True, text=True)


def main() -> int:
    assert list(sr.FORMULAS.keys()) == ["xu"], f"expected ['xu'], got {list(sr.FORMULAS.keys())}"
    assert len(sr.CASKS) == 0, f"expected 0 casks, got {len(sr.CASKS)}"

    with tempfile.TemporaryDirectory(prefix="ripetap-brew-tap-test-") as td:
        out = Path(td)
        ver = "1.2.3"
        spec = sr.FORMULAS["xu"]
        vtag = f"v{ver}" if spec.leading_v else ver
        lines = []
        for tgt in sr.TARGETS:
            fn = f"{spec.archive_prefix}-{vtag}-{tgt}.tar.gz"
            lines.append(f"{fake_sha(fn)}  {fn}")
        sums_file = out / "SHA256SUMS"
        sums_file.write_text("\n".join(lines) + "\n", encoding="utf-8")

        subprocess.run(
            [
                sys.executable,
                str(ROOT / "scripts" / "sync_release.py"),
                "--app", "xu",
                "--version", ver,
                "--sums-file", str(sums_file),
                "--out-dir", str(out),
            ],
            check=True,
            capture_output=True,
            text=True,
        )

        gen_formulas = sorted((out / "Formula").glob("*.rb"))
        assert len(gen_formulas) == 1, len(gen_formulas)
        ruby_check(gen_formulas[0])

        # Fail-closed: missing digest must exit non-zero
        bad_sums = out / "BAD_SUMS"
        bad_sums.write_text(f"{fake_sha('other')}  unrelated.tar.gz\n", encoding="utf-8")
        r_miss = subprocess.run(
            [
                sys.executable,
                str(ROOT / "scripts" / "sync_release.py"),
                "--app", "xu", "--version", ver,
                "--sums-file", str(bad_sums), "--out-dir", str(out),
            ],
            capture_output=True, text=True,
        )
        assert r_miss.returncode != 0 and "Missing valid SHA-256" in (r_miss.stdout + r_miss.stderr)

        # Fail-closed: zero placeholder digest refused
        zero_sums = out / "ZERO_SUMS"
        zero_sums.write_text(f"{'0' * 64}  xu-v{ver}-macos-arm64.tar.gz\n", encoding="utf-8")
        r_zero = subprocess.run(
            [
                sys.executable,
                str(ROOT / "scripts" / "sync_release.py"),
                "--app", "xu", "--version", ver,
                "--sums-file", str(zero_sums), "--out-dir", str(out),
            ],
            capture_output=True, text=True,
        )
        assert r_zero.returncode != 0 and "Placeholder zero" in (r_zero.stdout + r_zero.stderr)

    # Syntax-check live Formula/xu.rb
    live = sorted((ROOT / "Formula").glob("*.rb"))
    assert [p.name for p in live] == ["xu.rb"], live
    ruby_check(live[0])

    print("[RIPETAP HOMEBREW-TAP SYNC TESTS] PASS (1 formula (xu) + 0 casks + 1 live file)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
