# homebrew-tap

Official Homebrew tap for [`ripetap`](https://github.com/ripetap) desktop apps (`prompt`, `forge`) and CLI tools (`xu`, `xum`, `prompt`, `fatext`).

## Desktop Apps (Casks — Recommended on macOS)

Install native macOS `.app` bundles into `/Applications` so you can launch directly from Launchpad, Spotlight, Finder, or Dock (optional CLI wrappers are linked automatically into `PATH`):

### `prompt` — 令台 Prompt Desktop Terminal Emulator (`Prompt.app`)

```sh
brew install --cask ripetap/tap/prompt
```

- **App**: `/Applications/Prompt.app` (also links `prompt` and `xush` CLI commands)
- **Website**: [`prompt.xulang.org`](https://prompt.xulang.org)
- **Source**: [`nouoxu/prompt`](https://github.com/nouoxu/prompt)
- **Verification**: Verified against release `SHA256SUMS.txt` at [`nouoxu/prompt/releases`](https://github.com/nouoxu/prompt/releases)

### `forge` — 天工 Forge Desktop Code & Text Editor (`Forge.app`)

```sh
brew install --cask ripetap/tap/forge
```

- **App**: `/Applications/Forge.app` (also links `forge` CLI command)
- **Website**: [`forge.xulang.org`](https://forge.xulang.org)
- **Source**: [`nouoxu/forge`](https://github.com/nouoxu/forge)
- **Verification**: Verified against release `SHA256SUMS.txt` at [`nouoxu/forge/releases`](https://github.com/nouoxu/forge/releases)

## Formulas (CLI Tools)

### `xu` — Xu Programming Language Toolchain & Command Suite

```sh
brew install ripetap/tap/xu
xu --version
xu version --all
```

- **Commands included**: `xu`, `xu-fmt`, `xu-doc`, `xu-map`, `xu-doctor`, `xu-lsp`, `xu-desktop`, `xu-phone`, `xu-native`, `xu-setup`, `xu-update`, `xu-xacp` (with bundled stdlib `src/`, `packages/`, and `xu_native.h`)
- **Upgrade**: `brew upgrade ripetap/tap/xu` (recommended over `xu update` for Homebrew-managed installs)
- **Source**: [`ripetap/xu`](https://github.com/ripetap/xu)
- **Platforms**: macOS (`arm64` / `x64`), Linux (`arm64` / `x64`)
- **Verification**: Verified against release `SHA256SUMS` at [`ripetap/xu/releases`](https://github.com/ripetap/xu/releases)

### `xum` — GPU-First Multi-Core Media & AI Engine

```sh
brew install ripetap/tap/xum
xum --version
xum doctor
```

- **Source**: [`nouoxu/xum`](https://github.com/nouoxu/xum)
- **Platforms**: macOS (`arm64` / `x64`), Linux (`arm64` / `x64`)
- **Verification**: Verified against release `SHA256SUMS` at [`nouoxu/xum/releases`](https://github.com/nouoxu/xum/releases)

### `prompt` (CLI-only formula for Linux / headless)

```sh
brew install ripetap/tap/prompt
prompt --version
prompt --smoke
xush --version
```

- **Commands included**: `prompt`, `xush` (with bundled `assets/` fonts/icons and default `config.xun`)
- **License**: MIT License
- **Website**: [`prompt.xulang.org`](https://prompt.xulang.org)
- **Source**: [`nouoxu/prompt`](https://github.com/nouoxu/prompt)
- **Platforms**: macOS (`arm64` / `x64`), Linux (`arm64` / `x64`)

### `fatext` — Single-Binary CLI Client for `fatext.com`

```sh
brew install ripetap/tap/fatext
fatext --version
```

- **Source**: [`minrang/fatext-cli`](https://github.com/minrang/fatext-cli)
- **Verification**: Verified against release `SHA256SUMS` at [`https://fatext.com/dl/SHA256SUMS`](https://fatext.com/dl/SHA256SUMS)

## Release Sync Automation (`scripts/sync_release.py`)

No placeholder or unverified SHA-256 digests are committed to live `Formula/` or `Casks/`. To update or add any of the 11 releasable apps (`xu`, `prompt`, `forge`, `horizon`, `xubox`, `xum`, `fatext`, `xullm`, `nexus`, `xuplay`, `xuesp`) and 6 macOS Casks (`prompt`, `forge`, `horizon`, `xubox`, `xuplay`, `xuesp`) from a published release's real `SHA256SUMS[.txt]`:

```sh
python3 scripts/sync_release.py --list
python3 scripts/sync_release.py --app xuplay --version 0.2.0 --sums-url https://github.com/xu-language/xuplay/releases/download/v0.2.0/SHA256SUMS.txt
python3 scripts/test_sync_release.py
```
