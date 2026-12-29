#!/usr/bin/env python3
"""Generate or update Homebrew Formulas and Casks for all 11 xu-language apps from real SHA256SUMS."""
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


@dataclass(frozen=True)
class CaskSpec:
    name: str
    repo: str
    app_name: str
    display_name: str
    desc: str
    homepage: str
    asset_template: str  # uses {version} and {arch}
    binaries: tuple[str, ...]
    zap_dir: str


FORMULAS: dict[str, FormulaSpec] = {
    "xu": FormulaSpec(
        name="xu",
        class_name="Xu",
        repo="xu-language/xu",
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
        caveats="For Homebrew-managed installations, upgrade with `brew upgrade xu-language/tap/xu` instead of `xu update`.",
    ),
    "prompt": FormulaSpec(
        name="prompt",
        class_name="Prompt",
        repo="xu-language/prompt",
        desc="Pure-Xu GPU/framebuffer terminal emulator, DEC VT500 engine, and xush shell",
        homepage="https://prompt.xulang.org",
        license_expr='"MIT"',
        archive_prefix="prompt",
        leading_v=False,
        install_body=(
            'libexec.install "prompt", "xush", "assets", "config.xun"\n'
            '    doc.install "README.md", "README.zh-CN.md", "REFERENCES.md", "LICENSE"\n'
            '    bin.write_exec_script libexec/"prompt"\n'
            '    bin.write_exec_script libexec/"xush"'
        ),
        test_body=(
            'assert_match version.to_s, shell_output("#{bin}/prompt --version")\n'
            '    assert_match version.to_s, shell_output("#{bin}/xush --version")'
        ),
    ),
    "forge": FormulaSpec(
        name="forge",
        class_name="Forge",
        repo="xu-language/forge",
        desc="Pure-Xu cross-platform GPU/framebuffer code and text editor",
        homepage="https://forge.xulang.org",
        license_expr='"MIT"',
        archive_prefix="forge",
        leading_v=False,
        install_body=(
            'libexec.install "forge"\n'
            '    libexec.install "assets" if File.exist?("assets")\n'
            '    doc.install "README.md" if File.exist?("README.md")\n'
            '    doc.install "LICENSE" if File.exist?("LICENSE")\n'
            '    bin.write_exec_script libexec/"forge"'
        ),
        test_body='assert_match version.to_s, shell_output("#{bin}/forge --version")',
    ),
    "horizon": FormulaSpec(
        name="horizon",
        class_name="Horizon",
        repo="xu-language/horizon",
        desc="Pure-Xu cross-platform web browser engine and desktop app",
        homepage="https://horizon.xulang.org",
        license_expr='"MIT"',
        archive_prefix="horizon",
        leading_v=False,
        install_body=(
            'libexec.install "horizon"\n'
            '    libexec.install "assets" if File.exist?("assets")\n'
            '    doc.install "README.md" if File.exist?("README.md")\n'
            '    doc.install "LICENSE" if File.exist?("LICENSE")\n'
            '    bin.write_exec_script libexec/"horizon"'
        ),
        test_body='assert_match version.to_s, shell_output("#{bin}/horizon --version")',
    ),
    "xubox": FormulaSpec(
        name="xubox",
        class_name="Xubox",
        repo="xu-language/xubox",
        desc="Zero-GC, single-binary cross-platform container engine written in Xu",
        homepage="https://xubox.xulang.org",
        license_expr='"MIT"',
        archive_prefix="xubox",
        leading_v=False,
        install_body=(
            'bin.install "xubox"\n'
            '    doc.install "README.md" if File.exist?("README.md")\n'
            '    doc.install "LICENSE" if File.exist?("LICENSE")'
        ),
        test_body='assert_match version.to_s, shell_output("#{bin}/xubox --version")',
    ),
    "xum": FormulaSpec(
        name="xum",
        class_name="Xum",
        repo="xu-language/xum",
        desc="GPU-first multi-core media & AI engine written in Xu",
        homepage="https://github.com/xu-language/xum",
        license_expr='"MIT"',
        archive_prefix="xum",
        leading_v=True,
        install_body=(
            'libexec.install "xum", "native"\n'
            '    bin.write_exec_script libexec/"xum"\n'
            '    doc.install "README.md" if File.exist?("README.md")\n'
            '    doc.install "CHANGELOG.md" if File.exist?("CHANGELOG.md")'
        ),
        test_body='assert_match "xum #{version}", shell_output("#{bin}/xum --version")',
    ),
    "fatext": FormulaSpec(
        name="fatext",
        class_name="Fatext",
        repo="xu-language/fatext-cli",
        desc="Single-binary CLI client for fatext.com (E2EE messaging, MCP, P2P tunnels)",
        homepage="https://fatext.com",
        license_expr='"MIT"',
        archive_prefix="fatext",
        leading_v=True,
        install_body='bin.install "fatext"',
        test_body='assert_match version.to_s, shell_output("#{bin}/fatext --version")',
    ),
    "xullm": FormulaSpec(
        name="xullm",
        class_name="Xullm",
        repo="xu-language/xullm",
        desc="Pure-Xu local LLM inference engine and server",
        homepage="https://xullm.xulang.org",
        license_expr='"MIT"',
        archive_prefix="xullm",
        leading_v=False,
        install_body=(
            'bin.install "xullm"\n'
            '    doc.install "README.md" if File.exist?("README.md")\n'
            '    doc.install "LICENSE" if File.exist?("LICENSE")'
        ),
        test_body='assert_match version.to_s, shell_output("#{bin}/xullm --version")',
    ),
    "nexus": FormulaSpec(
        name="nexus",
        class_name="Nexus",
        repo="xu-language/nexus",
        desc="Pure-Xu game and interactive graphics engine toolchain",
        homepage="https://nexus.xulang.org",
        license_expr='"MIT"',
        archive_prefix="nexus",
        leading_v=True,
        install_body=(
            'libexec.install Dir["*"]\n'
            '    bin.write_exec_script libexec/"nexus" if (libexec/"nexus").exist?\n'
            '    bin.write_exec_script libexec/"bin"/"nexus" if (libexec/"bin"/"nexus").exist?'
        ),
        test_body='assert_match version.to_s, shell_output("#{bin}/nexus --version")',
    ),
    "xuplay": FormulaSpec(
        name="xuplay",
        class_name="Xuplay",
        repo="xu-language/xuplay",
        desc="Pure-Xu AirPlay screen-mirroring and audio receiver",
        homepage="https://github.com/xu-language/xuplay",
        license_expr='"MIT"',
        archive_prefix="xuplay",
        leading_v=False,
        install_body=(
            'bin.install "xuplay"\n'
            '    doc.install "README.md" if File.exist?("README.md")\n'
            '    doc.install "REFERENCES.md" if File.exist?("REFERENCES.md")'
        ),
        test_body='assert_match version.to_s, shell_output("#{bin}/xuplay --version")',
    ),
    "xuesp": FormulaSpec(
        name="xuesp",
        class_name="Xuesp",
        repo="xu-language/xuesp",
        desc="ESP32 BLE HID cluster controller, MQTT arbiter, and MCP hub in Xu",
        homepage="https://github.com/xu-language/xuesp",
        license_expr='"MIT"',
        archive_prefix="xuesp",
        leading_v=False,
        install_body=(
            'bin.install "xuesp"\n'
            '    doc.install "README.md" if File.exist?("README.md")\n'
            '    doc.install "REFERENCES.md" if File.exist?("REFERENCES.md")'
        ),
        test_body='assert_match version.to_s, shell_output("#{bin}/xuesp --version")',
    ),
}

CASKS: dict[str, CaskSpec] = {
    "prompt": CaskSpec(
        name="prompt",
        repo="xu-language/prompt",
        app_name="Prompt.app",
        display_name="Prompt",
        desc="Pure-Xu GPU/framebuffer terminal emulator, DEC VT500 engine, and xush shell",
        homepage="https://prompt.xulang.org",
        asset_template="Prompt-{version}-macos-{arch}.dmg",
        binaries=("prompt", "xush"),
        zap_dir="~/Library/Application Support/Prompt",
    ),
    "forge": CaskSpec(
        name="forge",
        repo="xu-language/forge",
        app_name="Forge.app",
        display_name="Forge",
        desc="Pure-Xu cross-platform GPU/framebuffer code and text editor",
        homepage="https://forge.xulang.org",
        asset_template="forge-{version}-macos-{arch}-app.tar.gz",
        binaries=("forge",),
        zap_dir="~/Library/Application Support/Forge",
    ),
    "horizon": CaskSpec(
        name="horizon",
        repo="xu-language/horizon",
        app_name="Horizon.app",
        display_name="Horizon",
        desc="Pure-Xu cross-platform web browser engine and desktop app",
        homepage="https://horizon.xulang.org",
        asset_template="horizon-{version}-macos-{arch}-app.tar.gz",
        binaries=("horizon",),
        zap_dir="~/Library/Application Support/Horizon",
    ),
    "xubox": CaskSpec(
        name="xubox",
        repo="xu-language/xubox",
        app_name="XuBox.app",
        display_name="XuBox",
        desc="Zero-GC, single-binary cross-platform container engine and desktop app",
        homepage="https://xubox.xulang.org",
        asset_template="XuBox-{version}-macos-{arch}-app.tar.gz",
        binaries=("XuBox",),
        zap_dir="~/Library/Application Support/XuBox",
    ),
    "xuplay": CaskSpec(
        name="xuplay",
        repo="xu-language/xuplay",
        app_name="xuplay.app",
        display_name="XuPlay",
        desc="Pure-Xu AirPlay screen-mirroring and audio receiver",
        homepage="https://github.com/xu-language/xuplay",
        asset_template="xuplay-{version}-macos-{arch}-app.tar.gz",
        binaries=("xuplay",),
        zap_dir="~/Library/Application Support/XuPlay",
    ),
    "xuesp": CaskSpec(
        name="xuesp",
        repo="xu-language/xuesp",
        app_name="xuesp.app",
        display_name="XuESP",
        desc="ESP32 BLE HID cluster controller, MQTT arbiter, and MCP hub in Xu",
        homepage="https://github.com/xu-language/xuesp",
        asset_template="xuesp-{version}-macos-{arch}-app.tar.gz",
        binaries=("xuesp",),
        zap_dir="~/Library/Application Support/XuESP",
    ),
}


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


def render_cask(spec: CaskSpec, version: str, sums: dict[str, str]) -> str:
    ver = version.lstrip("vV")
    arm_fn = spec.asset_template.format(version=ver, arch="arm64")
    x64_fn = spec.asset_template.format(version=ver, arch="x64")
    arm_sha = sums.get(arm_fn, "")
    x64_sha = sums.get(x64_fn, "")
    if not HEX64_RE.match(arm_sha):
        raise SystemExit(f"Missing valid SHA-256 for {spec.name} cask asset {arm_fn}")
    if not HEX64_RE.match(x64_sha):
        raise SystemExit(f"Missing valid SHA-256 for {spec.name} cask asset {x64_fn}")
    url_tpl = spec.asset_template.replace("{version}", "#{version}").replace("{arch}", "#{arch}")
    bins = "\n".join(
        f'  binary "#{{appdir}}/{spec.app_name}/Contents/MacOS/{b}"' for b in spec.binaries
    )
    return (
        f'cask "{spec.name}" do\n'
        '  arch arm: "arm64", intel: "x64"\n\n'
        f'  version "{ver}"\n'
        f'  sha256 arm:   "{arm_sha}",\n'
        f'         intel: "{x64_sha}"\n\n'
        f'  url "https://github.com/{spec.repo}/releases/download/v#{{version}}/{url_tpl}"\n'
        f'  name "{spec.display_name}"\n'
        f'  desc "{spec.desc}"\n'
        f'  homepage "{spec.homepage}"\n\n'
        f'  app "{spec.app_name}"\n'
        f"{bins}\n\n"
        "  zap trash: [\n"
        f'    "{spec.zap_dir}",\n'
        "  ]\n"
        "end\n"
    )


def main() -> int:
    ap = argparse.ArgumentParser(description="Sync Homebrew Formulas/Casks from real SHA256SUMS")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--app", choices=sorted(FORMULAS.keys()))
    ap.add_argument("--version", default="")
    ap.add_argument("--kind", choices=["formula", "cask", "both"], default="both")
    ap.add_argument("--sums-file", type=Path)
    ap.add_argument("--sums-url", default="")
    ap.add_argument("--out-dir", type=Path, default=ROOT)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    if args.list:
        print("Formulas (11): " + ", ".join(FORMULAS.keys()))
        print("Casks (6):     " + ", ".join(CASKS.keys()))
        return 0
    if not args.app or not args.version:
        raise SystemExit("--app and --version are required (or use --list)")

    sums = fetch_sums(args.sums_file, args.sums_url)
    written: list[Path] = []
    if args.kind in ("formula", "both"):
        content = render_formula(FORMULAS[args.app], args.version, sums)
        dest = args.out_dir / "Formula" / f"{args.app}.rb"
        if args.dry_run:
            print(f"--- {dest} ---\n{content}")
        else:
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(content, encoding="utf-8")
            written.append(dest)
    if args.kind in ("cask", "both") and args.app in CASKS:
        content = render_cask(CASKS[args.app], args.version, sums)
        dest = args.out_dir / "Casks" / f"{args.app}.rb"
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
