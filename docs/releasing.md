# Releasing Fiest agent resources

Source review, repository visibility and provider publication are separate steps.
The build and CI perform no uploads, deployments or publication.

## Prepare and check the source

1. Make changes on a branch in the private preparation repository and review them
   through a PR. Keep development commits and PR records there. Do not open
   preparation PRs in the repository reserved for the first public snapshot.
2. Edit provider files under `providers/`. Skills are edited in fiest-services
   and copied into `skills/` with `bun run mcp:skill:sync -- --agents-root
   <this checkout>` there, which refuses a changed skill without a higher
   metadata version. For a skill or adapter update, raise that package's
   `packageVersion` in `catalog.json` and in every provider manifest of the
   package, then rebuild. Do not edit generated copies in `plugins/` or `cursor/`.
3. Run these commands from the repository root:

   ```sh
   python3 scripts/build_packages.py --sync-plugins
   python3 -m unittest discover -s tests -p 'test_*.py'
   python3 scripts/build_packages.py --check-plugins
   python3 scripts/build_packages.py --output dist/review
   claude plugin validate --strict --profile directory plugins/fiest
   claude plugin validate --strict --profile directory plugins/fiest-app
   ```

   Use a fresh output directory for every build. Keep its checksum manifest.
   The sync command updates expected plugin files, refuses symlinks and extra
   files, and never deletes files. CI checks the complete committed plugins and
   the Cursor marketplace.
4. Load the exact plugin with `claude --plugin-dir ./plugins/fiest` or
   `claude --plugin-dir ./plugins/fiest-app`. Check that the skill and its
   references load, the MCP endpoint is correct, and synthetic workflow examples
   preserve approval and retry rules. Local validation does not replace the
   portal's validation and security scan.
5. Check provider schemas when their metadata changes. Reuse existing server
   acceptance evidence for packaging-only changes. Server changes need their own
   beta acceptance and production release checks; a README edit does not require
   another production write test.

Package `fiest` `0.2.3` uses skill `fiest-mcp` `0.5.2`. The published OpenAI
`0.2.2` artifact contains skill `0.5.1` and remains unchanged. Upload the new package through OpenAI's
version-update flow; source changes alone do not update a provider listing.
Keep reviewer-only metadata outside this repository and preserve the existing
OAuth configuration and scopes for a skill-only update.

Package `fiest-app` `0.1.0` uses skill `fiest-app-mcp` `0.1.0`. Its server is in
private beta and it has no provider listing. Any OpenAI, Claude directory or
Cursor marketplace submission for it, like making the repository public, is a
separate step that needs explicit approval. Confirm its OpenAI category and
consumer policy links before a submission.

The Cursor marketplace (`.cursor-plugin/marketplace.json`) lists both packages'
Cursor plugins from `cursor/`. Committing it publishes nothing; submitting it to
Cursor's marketplace is a separate, approved step.

## Prepare the first public snapshot

Finish content, installation checks and review in private preparation first.
Audit the selected source and generated artifacts for credentials, private
instructions, customer data and reviewer material. Private working rules belong
in ignored `AGENTS.md` and `CLAUDE.md` files outside the complete plugin folder.
Ignoring a file does not remove an earlier committed copy.

Create the final repository from the approved files with one initial commit and
one initial push. Do not transfer preparation refs, tags, PRs, issues, Actions
logs, artifacts or local Git metadata. Any replacement of an existing shared
snapshot requires explicit approval of that operation. Git history cleanup alone
does not remove GitHub's hosted records.

Build and validate from the exact final commit. Record its file inventory and
checksums, and verify that no private instruction files are tracked. Repeat the
checks if the candidate changes. Keep the repository private through this review.

## Submit the Claude plugin privately

Anthropic permits private validation and submission. Public visibility is
required before the plugin goes live. Follow the current
[submission instructions](https://claude.com/docs/plugins/submit).

1. Use the Claude workspace that owns the existing Fiest MCP connector. Keep the
   connector URL and the plugin endpoint equal to `https://mcp.fiest.io/mcp`.
2. With the operator's approval, connect GitHub with push access to the final
   repository, grant the Claude GitHub App access to that repository, and confirm
   the source upload to Anthropic. Grant only the access needed for this source.
3. Submit the final `Fiest-Oy/fiest-agents` repository, plugin path `plugins/fiest`,
   tracking `main`. Do not submit a temporary preparation repository or versioned
   output path. Anthropic locks the repository and folder after submission.
4. Run portal validation against the final commit. Check listing details and
   answer data handling questions for the actual workflows, including customer
   details in receipts and invoices and any file transfers. Have the operator
   review the compliance acknowledgements. Leave auto-publish off.
5. Submit for review, verify the resulting status, and pair the plugin with the
   existing connector. A change to the source commit requires fresh validation.

The existing connector's directory listing and the new skill bundle are separate
submissions. A connector listing edit does not publish a skill.

## Publish and maintain

After review passes and publication is explicitly approved, make the audited
repository public. In the Claude portal, check for new commits and publish the
passing version through the available reviewer or publisher flow. Verify an
installation from the directory and check that the connector and plugin expose
one set of tools when both are installed.

Later releases can use normal reviewed commits. Raise the plugin version for
every release and retain checksum records. The first public snapshot requirement
does not remove the need to review future updates.

A skill cannot enable a Fiest feature or expand a grant. Additional scopes need
the normal OAuth consent flow. Campaign and Surplus proposals retain their Fiest
review-page confirmation. Exact targets, explicit approval, optimistic versions
and retry keys remain required.
