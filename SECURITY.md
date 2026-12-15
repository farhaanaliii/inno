# Security

Report security issues privately through GitHub Security Advisories for this
repository, or by email to i.farhanali.dev@gmail.com. Please do not open a
public issue for a vulnerability.

The toolchain wheel builder downloads only the pinned official Inno Setup
release from the jrsoftware/issrc GitHub release and verifies its SHA-256
before installing or packaging it. A checksum mismatch stops the build.

Never commit signing certificates, private keys, license keys, or passwords.
Signing configuration in this project refers to environment variables and
local paths only.
