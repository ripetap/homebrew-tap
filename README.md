# homebrew-tap

Official Homebrew tap for [`ripetap/xu`](https://github.com/ripetap/xu).

## Formula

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

## Release Sync Automation (`scripts/sync_release.py`)

No placeholder or unverified SHA-256 digests are committed to live `Formula/`. To update the `xu` formula from a published release's real `SHA256SUMS`:

```sh
python3 scripts/sync_release.py --list
python3 scripts/sync_release.py --app xu --version 0.21.7 --sums-url https://github.com/ripetap/xu/releases/download/v0.21.7/SHA256SUMS
python3 scripts/test_sync_release.py
```
