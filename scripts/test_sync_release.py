#!/usr/bin/env python3
"""Offline fixture test for scripts/sync_release.py + ruby -c syntax check on all formulas & casks."""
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
    assert len(sr.FORMULAS) == 11, f"expected 11 formulas, got {len(sr.FORMULAS)}"
    assert len(sr.CASKS) == 6, f"expected 6 casks, got {len(sr.CASKS)}"

    with tempfile.TemporaryDirectory(prefix="brew-tap-test-") as td:
        out = Path(td)
        ver = "1.2.3"
        lines: list[str] = []
        for name, spec in sr.FORMULAS.items():
            vtag = f"v{ver}" if spec.leading_v else ver
            for tgt in sr.TARGETS:
                fn = f"{spec.archive_prefix}-{vtag}-{tgt}.tar.gz"
                lines.append(f"{fake_sha(fn)}  {fn}")
        for name, cspec in sr.CASKS.items():
            for arch in ("arm64", "x64"):
                fn = cspec.asset_template.format(version=ver, arch=arch)
                lines.append(f"{fake_sha(fn)}  {fn}")
        sums_file = out / "SHA256SUMS.txt"
        sums_file.write_text("\n".join(lines) + "\n", encoding="utf-8")

        for name in sr.FORMULAS:
            subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "scripts" / "sync_release.py"),
                    "--app", name,
                    "--version", ver,
                    "--sums-file", str(sums_file),
                    "--out-dir", str(out),
                    "--kind", "both",
                ],
                check=True,
                capture_output=True,
                text=True,
            )

        gen_formulas = sorted((out / "Formula").glob("*.rb"))
        gen_casks = sorted((out / "Casks").glob("*.rb"))
        assert len(gen_formulas) == 11, len(gen_formulas)
        assert len(gen_casks) == 6, len(gen_casks)
        for p in gen_formulas + gen_casks:
            ruby_check(p)

        # Fail-closed: missing digest must exit non-zero
        bad_sums = out / "BAD_SUMS.txt"
        bad_sums.write_text(f"{fake_sha('other')}  unrelated.tar.gz\n", encoding="utf-8")
        r_miss = subprocess.run(
            [
                sys.executable,
                str(ROOT / "scripts" / "sync_release.py"),
                "--app", "xuplay", "--version", ver,
                "--sums-file", str(bad_sums), "--out-dir", str(out),
            ],
            capture_output=True, text=True,
        )
        assert r_miss.returncode != 0 and "Missing valid SHA-256" in (r_miss.stdout + r_miss.stderr)

        # Fail-closed: zero placeholder digest refused
        zero_sums = out / "ZERO_SUMS.txt"
        zero_sums.write_text(f"{'0' * 64}  xuplay-{ver}-macos-arm64.tar.gz\n", encoding="utf-8")
        r_zero = subprocess.run(
            [
                sys.executable,
                str(ROOT / "scripts" / "sync_release.py"),
                "--app", "xuplay", "--version", ver,
                "--sums-file", str(zero_sums), "--out-dir", str(out),
            ],
            capture_output=True, text=True,
        )
        assert r_zero.returncode != 0 and "Placeholder zero" in (r_zero.stdout + r_zero.stderr)

    # Also syntax-check all existing live Formula & Cask files
    live = sorted((ROOT / "Formula").glob("*.rb")) + sorted((ROOT / "Casks").glob("*.rb"))
    for p in live:
        ruby_check(p)

    print(f"[HOMEBREW-TAP SYNC TESTS] PASS (11 formulas + 6 casks + {len(live)} live files)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
