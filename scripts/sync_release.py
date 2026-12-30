#!/usr/bin/env python3
"""Generate or update the Homebrew Formula for ripetap/xu from real SHA256SUMS."""
from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path
import re
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
HEX64_RE = re.compile(r"^[0-9a-f]{64}$")
TARGETS = ("macos-arm64", "macos-x64", "linux-arm64", "linux-x64")


@dataclass(frozen=True)
class FormulaSpec:
    name: str
    class_name: str
    repo: str
    desc: str
    homepage: str
    license_expr: str
    archive_prefix: str
    leading_v: bool
    install_body: str
    test_body: str
    caveats: str = ""


FORMULAS: dict[str, FormulaSpec] = {
    "xu": FormulaSpec(
        name="xu",
        class_name="Xu",
        repo="ripetap/xu",
        desc="Systems language with inferred ownership, zero GC, and M:N concurrency",
        homepage="https://xulang.org",
        license_expr=":cannot_represent",
        archive_prefix="xu",
        leading_v=True,
        install_body=(
            'libexec.install "bin", "src", "packages", "include", "VERSION", "TARGET", "bundle.json"\n'
            '    %w[editors examples env.sh].each { |entry| libexec.install entry if File.exist?(entry) }\n'
            '    doc.install "README.md" if File.exist?("README.md")\n'
            '    doc.install "LICENSE" if File.exist?("LICENSE")\n'
            '    include.install_symlink libexec/"include/xu_native.h" if (libexec/"include/xu_native.h").exist?\n'
            '    %w[xu xu-desktop xu-doc xu-doctor xu-fmt xu-lsp xu-map xu-native xu-phone xu-setup xu-update xu-xacp].each do |tool|\n'
            '      tool_path = libexec/"bin"/tool\n'
            '      bin.write_exec_script tool_path if tool_path.exist?\n'
            '    end'
        ),
        test_body='assert_match version.to_s, shell_output("#{bin}/xu --version")',
        caveats="For Homebrew-managed installations, upgrade with `brew upgrade ripetap/tap/xu` instead of `xu update`.",
    ),
}

CASKS: dict[str, object] = {}


def parse_sums_text(raw: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for line in raw.splitlines():
        s = line.strip()
        if not s:
            continue
        parts = s.split(None, 1)
        if len(parts) != 2:
            continue
        digest = parts[0].lower()
        asset = Path(parts[1].strip().lstrip("*").removeprefix("./")).name
        if not HEX64_RE.match(digest):
            raise SystemExit(f"Invalid SHA-256 digest in checksums for {asset}: {parts[0]!r}")
        if digest == "0" * 64:
            raise SystemExit(f"Placeholder zero SHA-256 digest refused for {asset}")
        out[asset] = digest
    return out


def fetch_sums(sums_file: Path | None, sums_url: str) -> dict[str, str]:
    if sums_file is not None:
        return parse_sums_text(sums_file.read_text(encoding="utf-8"))
    if sums_url:
        if not sums_url.lower().startswith("https://"):
            raise SystemExit(f"Refusing non-HTTPS --sums-url: {sums_url}")
        with urllib.request.urlopen(sums_url, timeout=30) as resp:
            return parse_sums_text(resp.read().decode("utf-8"))
    raise SystemExit("Provide --sums-file or --sums-url")


def render_formula(spec: FormulaSpec, version: str, sums: dict[str, str]) -> str:
    ver = version.lstrip("vV")
    vtag = f"v{ver}" if spec.leading_v else ver

    def asset(t: str) -> str:
        return f"{spec.archive_prefix}-{vtag}-{t}.tar.gz"

    def require_sha(t: str) -> str:
        fn = asset(t)
        sha = sums.get(fn, "")
        if not HEX64_RE.match(sha):
            raise SystemExit(f"Missing valid SHA-256 for {spec.name} formula asset {fn}")
        return sha

    cav = ""
    if spec.caveats:
        cav = f'\n\n  def caveats\n    <<~EOS\n      {spec.caveats}\n    EOS\n  end'

    return (
        "# typed: false\n"
        "# frozen_string_literal: true\n\n"
        f"class {spec.class_name} < Formula\n"
        f'  desc "{spec.desc}"\n'
        f'  homepage "{spec.homepage}"\n'
        f'  version "{ver}"\n'
        f"  license {spec.license_expr}\n\n"
        "  on_macos do\n"
        "    on_arm do\n"
        f'      url "https://github.com/{spec.repo}/releases/download/v{ver}/{asset("macos-arm64")}"\n'
        f'      sha256 "{require_sha("macos-arm64")}"\n'
        "    end\n\n"
        "    on_intel do\n"
        f'      url "https://github.com/{spec.repo}/releases/download/v{ver}/{asset("macos-x64")}"\n'
        f'      sha256 "{require_sha("macos-x64")}"\n'
        "    end\n"
        "  end\n\n"
        "  on_linux do\n"
        "    on_arm do\n"
        f'      url "https://github.com/{spec.repo}/releases/download/v{ver}/{asset("linux-arm64")}"\n'
        f'      sha256 "{require_sha("linux-arm64")}"\n'
        "    end\n\n"
        "    on_intel do\n"
        f'      url "https://github.com/{spec.repo}/releases/download/v{ver}/{asset("linux-x64")}"\n'
        f'      sha256 "{require_sha("linux-x64")}"\n'
        "    end\n"
        "  end\n\n"
        "  def install\n"
        f"    {spec.install_body}\n"
        "  end"
        f"{cav}\n\n"
        "  test do\n"
        f"    {spec.test_body}\n"
        "  end\n"
        "end\n"
    )


def main() -> int:
    ap = argparse.ArgumentParser(description="Sync ripetap/xu Homebrew Formula from real SHA256SUMS")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--app", choices=sorted(FORMULAS.keys()))
    ap.add_argument("--version", default="")
    ap.add_argument("--sums-file", type=Path)
    ap.add_argument("--sums-url", default="")
    ap.add_argument("--out-dir", type=Path, default=ROOT)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    if args.list:
        print("Formulas (1): " + ", ".join(FORMULAS.keys()))
        print("Casks (0):    (none)")
        return 0
    if not args.app or not args.version:
        raise SystemExit("--app and --version are required (or use --list)")

    sums = fetch_sums(args.sums_file, args.sums_url)
    written: list[Path] = []
    content = render_formula(FORMULAS[args.app], args.version, sums)
    dest = args.out_dir / "Formula" / f"{args.app}.rb"
    if args.dry_run:
        print(f"--- {dest} ---\n{content}")
    else:
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(content, encoding="utf-8")
        written.append(dest)
    for p in written:
        print(f"Updated {p}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
