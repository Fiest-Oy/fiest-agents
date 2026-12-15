# Add a plugin

1. Create `plugins/<name>/` with the files in [architecture](architecture.md):
   the Claude and Cursor manifests, MCP files, skill, `skill-source.json`,
   README, LICENSE.txt, NOTICE and one auto-discovered `.claude-plugin/icon.png`.
   Keep the OpenAI and Antigravity manifests in `providers/<provider>/<name>/`
   so the ZIPs can reference the artwork outside the scanned folder.
2. Add the plugin's reviewed MCP endpoint to `ENDPOINTS`, its OpenAI package
   name to `OPENAI_NAMES`, its install names to `PLUGIN_NAMES` and `CLAUDE_NAMES`, its display name
   to `DISPLAY_NAMES`, its packaged icon path to `PACKAGE_LOGOS` and its
   Antigravity server name to `ANTIGRAVITY_NAMES`
   in `scripts/fiest_agents.py`. Keep the Antigravity name short: Antigravity
   calls a tool `mcp_<plugin>_<server>_<tool>` and drops any tool whose name is
   over 64 characters, and the check needs room for 39-character tool names.
3. Add the matching provider entry to `.claude-plugin/marketplace.json` and
   `.cursor-plugin/marketplace.json`:

   ```json
   {
     "name": "<name>",
     "source": "./plugins/<name>",
     "description": "The plugin's description, as in its manifests"
   }
   ```

4. Write the skill in Fiest Services (`skills/<skill>`), register it there in
   `scripts/mcp-skill-source.ts` and the sync's target table, and copy it here
   with `bun run mcp:skill:sync -- --agents-root <this checkout>`.
5. Run `python3 scripts/fiest_agents.py prepare-directory` after the sync, then run the tests.
