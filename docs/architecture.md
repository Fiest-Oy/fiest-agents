# Repository design

The repository holds a shared skill catalog and provider configurations for
Fiest Business. `skills/` is the source for the instructions in each package.

`skills/<name>/SKILL.md` is each skill's entry point. Focused references load only
for the relevant workflow. Examples use synthetic data and require fresh authorized
identifiers before real operations. `catalog.json` selects the shipped folders.

`providers/openai` and `providers/anthropic` hold client metadata and transport
configuration. Both generated bundles contain identical skill bytes. The remote
MCP endpoint is `https://mcp.fiest.io/mcp`; OAuth and current Fiest checks remain
authoritative. Transport configuration has no tokens, headers, local commands or
environment overrides. The OpenAI adapter explicitly requests the reviewed
OAuth scopes and preserves existing client registration. Those declarations
request consent; they never grant permissions or bypass restaurant setup.

Reviewer-only submission metadata and recordings are excluded from this snapshot.
The OpenAI adapter retains its public interface metadata; actual provider submission
can supply review material separately.

`plugins/fiest/` is the complete Claude plugin and its permanent directory
submission path. It contains regular files copied from the canonical skill,
Anthropic configuration, artwork and license notices. Do not edit those copies.
Run `python3 scripts/build_packages.py --sync-claude-plugin` after changing their
sources. Tests and CI compare the complete file inventory and bytes, rejecting
missing, changed or unexpected files and symlinks.

The repository root and `providers/anthropic` are not complete Claude plugins.
Load `plugins/fiest` with `claude --plugin-dir ./plugins/fiest` from the repository
root. No marketplace manifest or marketplace install command is required for
this local loading path or an Anthropic directory submission.

The complete generated ZIPs remain release artifacts under ignored `dist/`.
Released provider artifacts remain unchanged. Build a new version for later
skill or adapter updates rather than replacing an earlier release's ZIP.

CI validates and builds without credentials, databases, deployments or uploads.
Before the first public release, inspect the final snapshot, its history and its
generated artifacts. See [releasing](releasing.md) for the preparation and
publication boundaries.
