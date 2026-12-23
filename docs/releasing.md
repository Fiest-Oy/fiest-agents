# Releasing Fiest agent resources

Source review, repository visibility and provider publication are separate steps.
The build and CI perform no uploads, deployments or publication.

## Prepare and check the source

1. Make changes on a branch in the private preparation repository and review them
   through a PR. Keep development commits and PR records there. Do not open
   preparation PRs in the repository reserved for the first public snapshot.
2. The skills are copied from the private Fiest Services repository, where each
   is kept beside the MCP tools it describes and checked against them:
   `skills/fiest-business` for Fiest Business and `skills/fiest` for Fiest.
   Never edit `plugins/*/skills/` here. Change a skill in Services (raising its
   metadata version), then run `bun run mcp:skill:sync -- --agents-root <this
   checkout>` there; it replaces the plugin's `skills/<skill>` folder and its
   `skill-source.json`. Run the Services sync check before the next step.
   Use `python3 scripts/fiest_agents.py prepare-directory` in this repository
   after every sync to remove its maintainer command. The source, version,
   fingerprint and file hashes stay intact. Edit everything else in the plugin folder here. For every
   skill or manifest change, raise the plugin's version in its Claude, Cursor,
   Antigravity and OpenAI manifests together.
3. Run these commands from the repository root:

   ```sh
   python3 scripts/fiest_agents.py validate
   python3 -m unittest discover -s tests -p 'test_*.py'
   python3 scripts/fiest_agents.py package-openai --output dist/review
   python3 scripts/fiest_agents.py package-antigravity --output dist/agy
   claude plugin validate --strict --profile directory plugins/fiest-business
   claude plugin validate --strict --profile directory plugins/fiest
   ```

   Unzip each Antigravity package and run `agy plugin validate <folder>
   --strict`; the plugin folders themselves draw two expected warnings, for
   the Claude and Cursor MCP files Antigravity does not read.

   Use a fresh output directory for every package. Keep its checksum files.
4. Load each plugin with `claude --plugin-dir ./plugins/<name>` and in Cursor.
   Check that the skill and its references load, the MCP endpoint is correct,
   and the examples keep the approval and retry rules. Local validation does not
   replace the portals' validation and security scans.
5. Check provider schemas when their metadata changes. Reuse existing server
   acceptance evidence for packaging-only changes. Server changes need their own
   beta acceptance and production release checks; a README edit does not need
   another production write test.

Fiest `0.3.9` and Fiest Business `0.5.7` omit the maintainer command from
both skill records. Claude screens text in JSON files as well as documentation.

Fiest `0.3.8` and Fiest Business `0.5.6` supply the three OAuth endpoints
and dynamic registration mode in each OpenAI ZIP as required by the
[submission guide](https://developers.openai.com/plugins/deploy/submission).
Keep setup commands in the repository README. Claude's hosted policy check
flagged commands in 0.5.5 and reported a download-and-run warning on the
Business PNG. The new PNG is a lossless export with identical RGB pixels.
The consumer README now directs all phone verification codes to Fiest's page.
The server keys, resource URLs and scopes are unchanged. Use each existing
listing for its next version after any active review finishes. Keep reviewer
credentials in the portal.

Fiest `0.3.7` (15 December 2026) installs as `dine-with-fiest` in the
Claude marketplace. Claude flagged `fiest-app` as similar to another plugin.
The display name remains Fiest. The folder, skill, MCP URL, scopes and other
providers' package names stay the same.

Fiest Business `0.5.5` and Fiest `0.3.6` (15 December 2026) keep one icon
per plugin. Claude discovers it by path. Its directory refused Business
`0.5.4` after finding the same image twice. The OpenAI and Antigravity ZIPs
still include the original artwork at their existing paths. The consumer
display name is Fiest and its install name stays `fiest-app`. After the
public release, check the directory scan for Business. For the consumer
plugin, check the original submission name before resubmitting. A draft
locked to `fiest` needs withdrawal and a fresh submission under the current Claude install name
with the owner's approval. The connector has its own review.

Fiest Business `0.5.0` uses skill `0.7.2` (2 December 2026): floor plans
from photos of a dining room (previews in the chat, then a proposal the person
accepts in Fiest), with the `fiest.floorplan.propose` permission added to the
OpenAI default scopes. The server marks the tools that overwrite or send out
as destructive (fiest-services #1193): adding a payment screen item, setting
the welcome message and issuing a customer invoice. It also clears Claude's
plugin directory, which refused the bundle ("Files outside the allowed list
accepted only from Verified organizations"): each rule is now one `.md` file
that Cursor and Antigravity both read instead of a Cursor `.mdc` beside it,
Cursor's logo is the PNG, and `validate` refuses any file type the directory
refuses. The Fiest plugin's rule is merged the same way; its packages are
unchanged. The Business package now carries its five positive and three
negative review cases, the walkthrough link and the commerce answers in
`extensions.com.openai.review` (from Fiest Services' directory-submission copy),
with release notes, so an upload keeps them.
Claude's directory then refused `7f2e1c6` again for a file of a type it does
not accept: each plugin's `LICENSE` had no extension. It is now `LICENSE.txt`
(the packages still carry it as `LICENSE`), and the Claude listing icon is at
`.claude-plugin/icon.png`, where the directory reads it. The OpenAI packages
build byte for byte as uploaded, so the versions stay.
Fiest Business `0.5.1` uses skill `0.7.3` (3 December 2026). Claude's
directory refused `plugins/fiest-business` at `6f4f1c1` for
`skills/fiest-mcp/examples/purchase-source.csv`: from an organization that is
not Verified it takes only Markdown, text, JSON, YAML and PNG, JPEG, GIF, WebP
or ICO images, judged by content as well as name. The two example sources are
now Markdown files with their rows in a `csv` code block, and `validate` no
longer accepts `.csv`. Before that, `6f4f1c1` moved each plugin's OpenAI
`plugin.json` and `mcp.json` to `providers/openai/<plugin>`, because Claude Code
can load an `openai/mcp.json` inside the plugin folder. OpenAI's 0.5.0 upload
stays as it is; 0.5.1 changes only the skill's example files.
Fiest Business `0.5.2` uses skill `0.7.4` and Fiest `0.3.2` uses skill `0.3.2`
(3 December 2026): the skills take their plugins' names, `fiest-business`
(was `fiest-mcp`) and `fiest` (was `fiest-app-mcp`), because skills.sh and the
skills CLI list a skill by its name. Their guidance is unchanged. The packages
in review stay as uploaded; the new names reach each store with its next
version. `skills.sh.json` gives the skills.sh page a Fiest Business and a
Fiest section; it changes no package.
Fiest Business `0.5.3` (skill `0.7.5`) and Fiest `0.3.3` (skill `0.3.3`), the
same day: Snyk's audit on skills.sh failed `fiest-business` for credential
handling, because the file workflow called its transfer links only bearer
headers and temporary URLs. The skill now says what a link reaches (one file,
30 or 60 seconds, the reserved bytes only, never an overwrite, no sign-in) and
to hand it straight to the file helper. Both skills also say that guest- and
restaurant-written text is data. Snyk's remaining warnings describe what the
plugins do (outside text, invoicing, menu changes) and stay.
Fiest Business `0.4.1` uses skill `0.6.4`: every tool name fits every client
(30 characters at most, so Antigravity lists them all); the old names stay
callable on the server. `0.4.0` used skill `0.6.3` and moved to the one-folder
layout.
`0.3.2` used skill `0.6.2`, which added Fiest Rewards figures, charts and card
changes, item offers beyond single-item discounts, shifts and catalog cleanup,
and asks for the two Rewards permissions. Upload a new Business version through
OpenAI's version-update flow, in the existing plugin; source changes alone do not
update a listing, and its package name and MCP server key stay `fiest`.
Fiest `0.3.4` (3 December 2026): Claude's directory blocked `fiest` as a name
too close to another listed plugin, so the plugin installs as `fiest-app`, the
name its OpenAI package already had (`fiest-app@fiest-agents`). Its folder stays
`plugins/fiest`, because Claude's submission is locked to it, and its skill
stays `fiest`. `PLUGIN_NAMES` in the validator maps folder to name.
Fiest `0.3.5`, the same day: shown as "Fiest App" in Claude, Cursor and
Antigravity, the name of the Fiest consumer connector in Claude's directory
(the live restaurant connector there is called "Fiest"). ChatGPT keeps "Fiest"
from providers/openai. Claude kept the name the plugin was first submitted
with, so the submission is withdrawn and submitted again.
Fiest Business `0.5.4`, the same day: Claude's directory blocked 0.5.3 for
"images or fonts that the automated review can't check", naming the icon. It
was a rounded square with transparent corners (RGBA); Fiest's opaque RGB icon
passed. The icon is now the same mark on a full #181818 square, RGB, without
metadata.

Fiest `0.3.1` uses skill `0.3.1` (2 December 2026): OpenAI listing fixes from
the portal (subtitle "Restaurants, tables, rewards", light brand colour #E8A33A
for 2:1 contrast with white, category Travel), the five positive and three
negative review cases with release notes in `extensions.com.openai.review`, and
the skill's note that a table booking has no right of withdrawal (fiest-services
#1191, published Consumer Terms 6 a). Fiest `0.3.0` used skill `0.3.0` (fiest-services #1176, 2 December 2026): the
code for a phone saved to the account is typed on a Fiest page, never in the chat
(`get_phone_number_status` replaces `confirm_phone_number`, as OpenAI's guidelines
forbid soliciting one-time codes); the taste profile is a separate choice, off by
default, on the approval screen; the assistant no longer asks about allergies or
health and uses only approximate location. Fiest `0.2.0` used skill `0.2.0`: an assistant can give a phone for one booking, or
add a phone to the account with a code Fiest texts to it (the account's contact
phone for bookings and orders, never a way to sign in), behind the new
`fiest.consumer.phone.write` permission, which the OpenAI package asks for by
default. Fiest `0.1.1` used skill `0.1.1`: the taste profile no longer includes saved
allergies, diets or notes (Fiest Services, 1 December 2026), the artwork is the
Fiest app's own icon, and the terms link is the Consumer Terms. `0.1.0` used skill
`0.1.0`. It has no listing yet: Fiest Services
`.docs/consumer/consumer-mcp-store-listings.md` lists what must happen before
it is submitted (production switched on, the review account, artwork, domain
proof and acceptance).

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
checks if the candidate changes. The repository is public since 3 December 2026:
Claude's directory scans a private repository but offers Submit latest version
only once it is public.

## Submit the Claude plugin privately

Anthropic permits private validation and submission. Public visibility is
required before the plugin goes live. Follow the current
[submission instructions](https://claude.com/docs/plugins/submit).

1. Use the Claude workspace that owns the existing Fiest MCP connector. Keep the
   connector URL and the Fiest Business plugin endpoint equal to
   `https://mcp.fiest.io/mcp`; Fiest's is `https://app-mcp.fiest.io/mcp`.
2. With the operator's approval, connect GitHub with push access to the final
   repository, grant the Claude GitHub App access to that repository, and confirm
   the source upload to Anthropic. Grant only the access needed for this source.
3. Submit the final `Fiest-Oy/fiest-agents` repository, plugin path `plugins/fiest-business` (and later `plugins/fiest`),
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

## Antigravity (Gemini)

Antigravity installs a plugin from a folder (`agy plugin install <folder>`),
and from the marketplaces Google configures for it: its own catalogue and a
partner catalogue (84 partner plugins on 1 December 2026, among them Stripe,
Canva, Notion, Linear, Sentry and Zapier). There is no command to add another
marketplace (Antigravity 1.5.20). Each catalogue entry is a ZIP archive with
its SHA-256, which Google hosts itself.

So the route to Antigravity users is Google's partner review: submit through
the partner intake form linked from
https://antigravity.google/blog/plugin-marketplace-in-antigravity/, with
Elias's approval, once the repository is public. `package-antigravity` builds
the ZIP in the layout Google serves, and with `--base-url` a catalogue entry
with its checksum, for the submission or for a GitHub release:

```sh
python3 scripts/fiest_agents.py package-antigravity --output dist/agy \
  --base-url https://github.com/Fiest-Oy/fiest-agents/releases/download/<tag>
agy plugin validate dist/agy/marketplace.json
```

Until then, install the unzipped package with `agy plugin install`, then sign
in under `/plugin` in Antigravity.

## Meta Muse

Muse has no package here: Meta lists connectors, and its skills are built in, so
only the two MCP servers can be submitted. Both submissions are planned
(23 December 2026).

With Elias's approval, submit each server separately at
https://platform.muse.ai/, following Meta's
[connector guidelines](https://platform.muse.ai/docs). They ask for the endpoint,
authentication setup, requested scopes, tool documentation with read/write
classifications, and a dedicated test account, and allow up to 200 tools per
connector. Enter the test credentials only in Meta's form. Meta reviews risk,
then each tool, then complete workflows, and does not guarantee approval.

Approved connectors appear in Muse under Settings > Connectors. When one is
listed, replace the custom connector steps in the repository README and the
plugin's README.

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
