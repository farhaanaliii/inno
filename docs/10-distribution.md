# Distribution

## Wheels

Status: not published yet. The package is not on PyPI. The toolchain wheel
builder is implemented; the release workflow builds the driver sdist/wheel
plus both toolchain wheels on Windows and attaches them to a GitHub release.
PyPI publishing starts only after the package name is settled.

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

- `.github/workflows/ci.yml` runs pytest + ruff on main push and pull
  requests, code paths only, on Ubuntu and Windows. Docs-only edits run nothing.
- `.github/workflows/release.yml` builds the driver sdist/wheel on tag push
  (`v*`) and attaches them plus checksums to a GitHub release, reusing an
  existing release when the tag was created in the GitHub UI. It does not
  publish to PyPI yet.
- CI has a real ISCC compile gate on `windows-latest`: it downloads both
  pinned official Inno Setup editions, verifies checksums, builds both
  toolchain wheels, installs the x64 wheel, discovers it through
  `Toolchain.discover()`, and compiles a real installer with each edition.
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
