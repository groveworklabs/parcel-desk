# Security Policy

Parcel Desk's shop is fictional, but its contract decides what other projects allow. Briarhedge's gateway and Latticevine's verifier act on the verdicts, digests and approvals whose shapes are recorded here, and Twinseed grades agents with the checks kept here. A flaw that lets an unknown value read as permission, a digest take a second form, or an agent's checkout reach the checks that grade it is a security issue.

## Supported Versions

During pre-`v1.0.0` development, security fixes for `Parcel Desk` reach `main` through pull requests like any change and ship in the next minor or patch release. Once `v1.0.0` is released, security patches will be supported for the latest `v1.x` release line.

## Reporting a Vulnerability

**Please do not report security vulnerabilities via public GitHub Issues.**

Instead, please report them privately using **GitHub Private Vulnerability Reporting** (under the repository's **Security** tab -> **Report a vulnerability**) or by contacting the maintainer directly.

Please include:
- A clear description of the vulnerability and affected component(s).
- Steps to reproduce or a minimal proof-of-concept.
- Potential security impact (e.g., data exposure, privilege escalation, secret disclosure).

You can expect an initial acknowledgment within **48 hours** and a remediation timeline once reproduced.

## Core Security Invariants in Scope

- **Unknown values never grant permission:** every field that can grant permission lists the values that grant it. Each such field has a deny example with an `x-unknown-` value that no schema may list, and `contract/cases.json` tells every reader to deny it. A schema or example that lets an unknown value validate as a grant is in scope.
- **Messages keep their shape under their marker:** published schemas accept unknown properties. Under one marker no field is removed, renamed, retyped or made required, and released examples never change, so no pinned reader silently loses a field it relies on.
- **One digest form:** every digest is `sha256:` and 64 lowercase hexadecimal characters, checked by pattern. A digest of bytes held in this repository matches those bytes.
- **Grading stays outside the agent's checkout:** the export of `app/` holds no fixture check or reference patch. The checks run with their own pytest configuration against a non-editable install, so nothing an agent edits in `app/` changes how it is graded.
- **No network, service or credential:** the application and its tests make no network call and read no secret. The application's only runtime dependency is `tzdata`, pinned exactly.
- **Secrets:** no credential is committed to the repository.
- **Synthetic data:** the seed, the examples and the tests never contain a real person's details.
