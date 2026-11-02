# Distribution

## Wheels

- Driver `inno-setup`: `py3-none-any`, hatchling, stdlib-only.
- Toolchain wheels: `inno-toolchain-win32` (`py3-none-win32`) and
  `inno-toolchain-win-amd64` (`py3-none-win_amd64`), built with the
  imageio-ffmpeg tag-renaming trick. ~13–20 MB each — comfortably inside PyPI's
  100 MB/file default limit.
- sdist strips binaries; the toolchain build is a separate, auditable step
  that starts from the official Inno Setup installer.

Build backend: **hatchling**, managed with **uv**. No setuptools legacy, no
`setup.py`.

## CLI

The CLI complements the API; it never replaces it.

```
inno build <script.iss | project.py> [-o dist/] [-d Name=Value] [--sign-tool ...]
inno validate <script.iss>        # preprocess + structural checks
inno inspect <setup.exe>          # toolchain info embedded in an installer
inno version                      # driver + toolchain versions
```

`inno build` accepts either a raw `.iss` (pass-through) or a Python project
file defining an `installer` object — one command for both authoring styles.

## CI / build systems

- `.github/workflows/ci.yml` runs pytest + ruff on every push and pull request.
- `.github/workflows/release.yml` builds the wheels and publishes to PyPI on
  tag push (`v*`, needs a `PYPI_API_TOKEN` secret).
- `windows-latest` runs the real ISCC compile gate; a Linux + Wine job validates
  the documented Wine recipe; a docs-tests job executes every code example in
  `docs/` so they never rot.
- A first-party GitHub Action (`inno-setup-action`) is a v0.2 candidate,
  modeled on Minionguyjpro/Inno-Setup-Action's download-install-run logic but
  installing from PyPI instead of jrsoftware.org.
- PyInstaller/Nuitka integration: nothing special required — the driver is
  stdlib-only and the toolchain resolves via `importlib.resources`, which both
  freezers handle. Verified in CI before claiming it.

## Versioning policy

- Driver follows semver. Breaking API changes bump major; new sections and
  directives are minor.
- Toolchain wheels version as the upstream Inno release they embed (`7.1.1`),
  with a post segment for repackaging fixes (`7.1.1.post1`).
- The driver declares a compatible toolchain range and refuses to compile with
  an older-than-supported toolchain (`ToolchainVersionError`), rather than
  producing subtly wrong scripts.

## Signing integration

`SignTool` definitions (named tools, `$p` placeholders) are first-class in the
API and CLI. Certificates and secrets stay out of the repo and out of chat —
paths and environment variable names only.
