# Security policy

Security fixes target the latest 3.x release. Use Synapse only with repositories and workstations you trust. Local Git settings, filters and configured merge drivers can affect Git operations. Review generated tests before running them because they import project modules.

## Reporting a vulnerability

Use **Security → Report a vulnerability** on GitHub when private reporting is enabled. Otherwise contact the maintainer privately through a contact method listed on their GitHub profile. If no private route is available, open a public issue asking for a private reporting channel without describing the vulnerability.

Include the version, OS, impact and a minimal reproduction using disposable data. Never post credentials, private source, relay tokens, private keys or raw reports publicly.

## Data handling

- Keep the dashboard on loopback. It has no user login.
- Team presence is optional. Share only with trusted teammates. A relay token grants access to the team and does not verify individual identities.
- Keep tokens out of Git, shell transcripts and screenshots. Replace a leaked token and restart the relay and clients.
- Review exported JSON and CI artifacts for paths, names and commit metadata before distribution.
