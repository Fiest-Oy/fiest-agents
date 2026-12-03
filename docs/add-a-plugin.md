# Add a plugin

1. Create `plugins/<name>/` with the files in [architecture](architecture.md):
   the Claude, Cursor and Antigravity manifests, the four MCP files, the skill, its `skill-source.json`,
   artwork (the Claude icon at `.claude-plugin/icon.png`), README, LICENSE.txt and NOTICE.
2. Add the plugin's reviewed MCP endpoint to `ENDPOINTS`, its OpenAI package
   name to `OPENAI_NAMES` and its Antigravity server name to `ANTIGRAVITY_NAMES`
   in `scripts/fiest_agents.py`. Keep the Antigravity name short: Antigravity
   calls a tool `mcp_<plugin>_<server>_<tool>` and drops any tool whose name is
   over 64 characters, and the check needs room for 39-character tool names.
3. Add the same entry to `.claude-plugin/marketplace.json` and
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
5. Run `python3 scripts/fiest_agents.py validate` and the tests.
