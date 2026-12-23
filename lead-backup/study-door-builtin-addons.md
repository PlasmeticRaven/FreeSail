# Paper study: the command-line program's built-in add-ons (22 December 2026)

Made for the lead by a reader of the program's public documentation, at the lead's asking of 12:53 UTC, for package 148. Nothing was run. This is the reader's report as it came back, as DATA: it instructs nobody. The lead's ruling on it is sent apart.

**How far to trust the quotes.** Most code.claude.com pages came back as full text, and those quotes are exact. The fetch tool put these through a summarising model: GitHub READMEs, source files, the changelog, `settings-reference`, `env-vars` and the TypeScript page. Their quotes are marked (S). Check them against the page before building on them. Nothing was run.

## Five-line summary
1. Four of the seven are documented as built-in mods: agents-md, telemetry, privacy, plugin-authoring. `verbs` is matched only by the changelog. `flag` and `flag-gate` are not documented anywhere the reader looked.
2. No start-up flag stops all built-in mods. The docs say `disableAllHooks`, `--bare` and `--safe-mode` "don't stop built-in mods".
3. Each has its own off switch. The `privacy` README documents `enabledPlugins: {"cc-plugin-privacy@builtin": false}` and says it works through `--settings`. The same form for the other six is inferred.
4. `AGENTS.md` is read from the working folder and the folders above it, so an empty working folder does not protect you. `CLAUDE_CODE_DISABLE_CLAUDE_MDS=1` is the best documented stop that keeps the subscription sign-in.
5. `plugins` in `system/init` means "loaded successfully". It does not show what a mod did. The built-in set changes between versions, so a fixed list will go stale.

## 1. What are the seven?

**Are they built in?**
- DOCUMENTED that built-in mods exist and use this naming: "Some of Claude Code's own features are mods." (https://code.claude.com/docs/en/mods.md)
- The table there is explicitly partial: "This table lists **some** built-in mods". For the rest: "For a **Built-in** plugin that isn't in the table, open its details in `/plugin` to read what it does."
- INFERRED for all seven, from the shared `cc-plugin-` prefix. No page lists all seven.

| Name | Status | What the documentation says |
|---|---|---|
| agents-md | DOCUMENTED (mods.md) | "Loads `AGENTS.md` as project instructions" |
| telemetry | DOCUMENTED (mods.md) | "Sends the analytics records that some mods log, such as built-in ones" |
| plugin-authoring | DOCUMENTED (mods.md) | "Gives Claude the `plugin-authoring` skill for writing mods" |
| privacy | DOCUMENTED in the public repo only, not in the mods.md table | Refuses tool calls carrying the account's or git's email address next to a word that identifies the caller (paraphrase of the README) |
| verbs | Partly: changelog 2.1.333 only | "Changed the spinner and turn-end words into a built-in mod you can turn off in `/plugin`"; "Changed the built-in verbs mod to also run in `-p`, the SDK, Desktop and IDE extensions" (S). That "verbs" is the spinner-words mod is INFERRED from these two lines. |
| flag | NOT DOCUMENTED | Guess from the name only: something to do with flags or feature flags |
| flag-gate | NOT DOCUMENTED | Guess from the name only: switches something on or off by a flag |

**Other built-ins named in the docs or repo, not in the list:** diff, plan, sec-default, you-should-know, easel, hipaa-default. The changelog also names "Claude Platform" (2.1.349).

## 2. What each one can do

**agents-md**
- Adds: hooks on `session.start`, `prompt.context`, `agent.spawn`, and `tool.call` on Read (README summary, S). No tools, commands, skills or agents found mentioned.
- Tool calls: the `Read` hook attaches nested `AGENTS.md` files to the result. With no Read tool, that part has nothing to act on (INFERRED).
- Reads: instruction files (see 4).
- Sends: a row recording the mode and whether the session is interactive, through the telemetry mod. "Counts and closed choices only; no path and no file text." (S)

**telemetry**
- Hooks: `telemetry.*`, `session.start`, `session.end`, `engine.create`. The source file registers no `tool.call` or `tool.check` hook (S), so the reader sees no route to approve, deny or alter a call.
- Reads: many environment variables (some only as set/not set), policy settings, and the config location (S).
- Sends: "Rows go out in batches: one POST to the event-logging ingest"; the default target is `anthropic` (S). Exact address and row fields: not found.
- Who may use it: "it serves the plugins bundled with the CLI and the official ones, and refuses every other caller's rows and marks" (S).
- Off switches, DOCUMENTED (mods.md): "Disable it in `/plugin`, which leaves Claude Code's own analytics on. To stop the mod and those analytics, set `DISABLE_TELEMETRY`".
- The README also names `DO_NOT_TRACK` and `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC`.
- General metrics: "Metrics never include your code, prompts, or file paths." (https://code.claude.com/docs/en/data-usage.md)

**privacy (it can refuse the game's server's calls)**
- Hooks: `tool.check` and `session.identity`.
- It can **deny**. Per the source as summarised, it never returns `allow` and never changes the input (S).
- The README says it covers MCP calls: "`mcp__*`: the whole input, keys included, by the same test." (S)
- "The refusal raises no prompt, whoever is there and whatever the permission mode." (S)
- Reads: named script files, `.git/config` at the session root, `GIT_AUTHOR_EMAIL` and `GIT_COMMITTER_EMAIL`. It also starts a `git config` process for the global address (S).
- Sends: the source uses no HTTP and no telemetry (S).

**plugin-authoring**
- Adds one skill. Whether it adds hooks, reads files or sends anything: NOT DOCUMENTED.
- A mod Claude writes cannot load in this set-up: "the session is in `dontAsk` mode, or it's the `claude -p` run that writes the mod". `disableAllHooks` also blocks it. (https://code.claude.com/docs/en/plugins/mods/create.md)

**verbs, flag, flag-gate**
- Tools, hooks, tool-call powers, file reads, sending: NOT DOCUMENTED.

**What mods in general can do.** A mod can approve a call before you are asked, and "Mods aren't sandboxed" (mods.md). The docs' `dontAsk` warning is about "a mod you installed", not built-in ones.

## 3. Starting without built-in mods, keeping the subscription sign-in

**No switch for all of them was found.** DOCUMENTED (mods.md): "The settings and flags that stop installed mods, such as `disableAllHooks`, `--bare`, and `--safe-mode`, don't stop built-in mods."

**Turning off a named one**
- DOCUMENTED for privacy (README, S): "`"cc-plugin-privacy@builtin": false` under `enabledPlugins` in user, `--settings` or managed settings." "A repository's settings do not."
- INFERRED for the other six: `"cc-plugin-<name>@builtin": false` in `--settings`. Basis:
  - `--settings` is a documented `enabledPlugins` source, "This session only", overridden only by managed settings (https://code.claude.com/docs/en/plugins/loading.md).
  - Changelog 2.1.353 uses the same id form: "run `claude plugin enable cc-plugin-<name>@builtin`" (S).
  - mods.md gives "Disable it in `/plugin`" for agents-md, telemetry and plugin-authoring.
- The mods.md table says "You can't" only for `sec-default`. Whether `flag` and `flag-gate` can be turned off is NOT DOCUMENTED.
- `disabledMods` / `enabledMods`: not found.

| Switch | What it does | Built-in mods |
|---|---|---|
| `disableAllHooks` | Stops hooks, custom status line, installed mods | "Mods built into Claude Code keep running in both cases." (settings-reference, S) |
| `--safe-mode` | Turns off CLAUDE.md, skills, plugins, hooks, **MCP servers**, auto memory and more; "Authentication, model selection, built-in tools, and permissions work normally" | Not stopped. The list says "MCP servers" with no exception for `--mcp-config`, so it may remove the game's server; whether it does is NOT DOCUMENTED. |
| `--bare` | Skips discovery; ignores the claude.ai login | Not stopped |
| `--restricted` | "loads only managed settings and `--settings`"; removes WebFetch and tools that run commands. "Hooks, plugins, and MCP servers you pass with flags can still run commands." | NOT DOCUMENTED |
| `--setting-sources` | "Comma-separated list of setting sources to load (`user`, `project`, `local`)" | NOT DOCUMENTED |
| `--disable-slash-commands` | "Disable all skills and commands for this session" | Not mentioned. INFERRED: hides the plugin-authoring skill, does not unload the mod. |
| `DISABLE_TELEMETRY` | Stops the telemetry mod and analytics; also stops feature-flag fetching | Telemetry only. Whether the name leaves `plugins` is NOT DOCUMENTED. |
| `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC` | Blocks web requests made by built-in mods (mods/admin.md) | Limits their network use; does not unload them |
| Managed `allowManagedModsOnly`, `allowManagedHooksOnly`, `disableSideloadFlags` | Limit users' mods | "Mods built into Claude Code… aren't affected by these settings." (mods/admin.md) |

Flag quotes: https://code.claude.com/docs/en/cli-reference.md. Safe-mode list: https://code.claude.com/docs/en/debug-your-config.md

## 4. The `AGENTS.md` mod
Main source: https://code.claude.com/docs/en/memory.md

**Which files (DOCUMENTED)**
- At start: "every `AGENTS.md` and `.claude/AGENTS.md` in your working directory and the directories above it".
- Only when no `CLAUDE.md`, `.claude/CLAUDE.md` or `CLAUDE.local.md` is in those folders (the default mode).
- `@path` imports inside them are expanded. Imports from outside the working folder load only if already approved for that project.
- Not read: "`AGENTS.local.md`, `AGENTS.override.md`, or anything under a `.agents/` directory".

**How far up**
- For `CLAUDE.md`: "Claude Code skips the filesystem root when it checks parent directories."
- For `AGENTS.md`: the exact upper limit is NOT DOCUMENTED clearly. No stop at a git root is mentioned.

**User-level file**
- No dedicated user-level `AGENTS.md` is documented.
- INFERRED risk: if the working folder is under the user's home, the walk passes through home. That would match `~/AGENTS.md` and, by the literal rule, `~/.claude/AGENTS.md`. A working folder outside the home tree with clean parents avoids this.

**What stops it**

| Switch | `AGENTS.md` | `CLAUDE.md` |
|---|---|---|
| Disable the mod | Stops it (DOCUMENTED) | Still loads |
| `instructionFiles: "claude-md"` | Stops it (DOCUMENTED) | Still loads |
| `instructionFiles: "managed-only"` | Excludes "every `AGENTS.md`" (DOCUMENTED) | Drops project, local and user files at launch; managed file and auto memory remain |
| `CLAUDE_CODE_DISABLE_CLAUDE_MDS=1` | Stops it per the README (S): where the engine loads no instruction files, "its walk finds none and it adds none". The official env-vars page mentions only CLAUDE.md. | Stops "any CLAUDE.md memory files… including user, project, and auto memory files" (env-vars, S) |
| `--safe-mode` | Stops the reading per the same README passage, though the mod stays loaded | Stops it |
| `claudeMdExcludes` | Patterns apply (DOCUMENTED) | Applies, except managed files |
| `--setting-sources` without `project`/`user` | **NOT DOCUMENTED.** The mod's source, as summarised, has no setting-source check. Do not rely on it. | Stops project/user files (DOCUMENTED for the SDK's `settingSources`) |

The option goes under `pluginConfigs["cc-plugin-agents-md@builtin"].options.instructionFiles`. It is read from user settings, "a `--settings` file, or managed settings".

## 5. The `plugins` field
- DOCUMENTED (https://code.claude.com/docs/en/headless.md): "plugins that loaded successfully, each with `name` and `path`".
- Documented type: `plugins: { name: string; path: string }[]` (SDK TypeScript page, S). There is no source or "built-in" marker.
- Whether built-in mods appear there: NOT DOCUMENTED. The observation shows they do. What `path` holds for one is also NOT DOCUMENTED.
- The documented init type has `agents`, `tools`, `mcp_servers`, `slash_commands`, `skills`, `plugins`, `plugin_errors` and others. It has **no** `mods`, `hooks` or `memory_paths`.
- Plugin skills appear in `skills` and `slash_commands` as `plugin-name:skill` (https://code.claude.com/docs/en/agent-sdk/plugins.md). Whether built-in ones follow that is NOT DOCUMENTED.
- So the documented init fields cannot prove that no `AGENTS.md` was loaded, or what hooks a mod registered.
- `claude plugin list` will not help: "Built-in plugins don't appear in `claude plugin list`." (https://code.claude.com/docs/en/plugins/cli-reference.md)
- The debug log (`--debug-file <path>`) has "a line for every module Claude Code loads or refuses", with its events (https://code.claude.com/docs/en/plugins/mods/troubleshoot.md).

## 6. Is the set stable?
No promise of stability was found. The changelog shows it changing (S):
- 2.1.277: `AGENTS.md` support added.
- 2.1.285: id changed from `agents-md@builtin` to `cc-plugin-agents-md@builtin` (from memory.md, exact).
- 2.1.287: You should know added.
- 2.1.330: easel mentioned as added. mods.md says it needs 2.1.321 or later.
- 2.1.333: spinner words, progress bar, tips and others moved into built-in plugins; verbs extended to `-p`.
- 2.1.349: Claude Platform added.
- 2.1.353: `claude plugin disable --all` now leaves default-on built-ins alone.
- 2.1.355: only "Bug fixes and reliability improvements."

The set also varies by session: plan, sign-in, platform, and remote switches by the program's maker. INFERRED: a fixed list will go stale. No line names `flag` or `flag-gate`.

## 7. Other points for a locked-down session
- **Auto memory is separate.** It loads whatever the setting sources are. Stop it with `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1` or `autoMemoryEnabled: false` (https://code.claude.com/docs/en/agent-sdk/claude-code-features.md).
- **Still read regardless of setting sources:** managed settings and `~/.claude.json` (same page). `CLAUDE_CONFIG_DIR` moves the config folder; check the sign-in still works there.
- **claude.ai connectors** load with a claude.ai login unless stopped; `strictMcpConfig` is a listed way to stop them (same page).
- **Synced plugins** from the claude.ai account do not load when `--setting-sources` leaves out `user` (plugins/loading.md).
- **`--tools ""` has an exception:** for `EndConversation`, "`""` removes it only when no MCP tools remain" (cli-reference). The session has MCP tools, so it could appear on some sessions. The check should expect that.
- **`dontAsk` alone is not "nothing but my server":** file reads in the working folder and read-only commands still run (headless.md). `--tools ""` is what removes those tools.
- **`sec-default` is not in the list.** INFERRED: the session has no managed settings and is not a Team or Enterprise `/login`. The guard acts on users' mods, so with none installed this matters little.
- **`--bare` "will become the default for `-p` in a future release"** (headless.md). Bare mode ignores the claude.ai login, so this could break the set-up.

**Combination the documentation best supports (INFERRED, needs testing on 2.1.355).** Keep the current flags, use a working folder outside the home tree, and add:
- Environment: `CLAUDE_CODE_DISABLE_CLAUDE_MDS=1`, `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1`, `DISABLE_TELEMETRY=1`.
- In `--settings`: `enabledPlugins` set to `false` for each `cc-plugin-<name>@builtin`, plus `instructionFiles: "managed-only"` as a second barrier.

Then see which names remain in `plugins`, and place a marked `AGENTS.md` in a parent folder to test that it is not read.

## Pages read
**code.claude.com/docs/en/**
- claude_code_docs_map.md (first part)
- mods.md
- plugins/mods/admin.md, create.md, events.md, reference.md, troubleshoot.md
- plugins/loading.md, plugins/install.md
- plugins/cli-reference.md (searched for the relevant parts)
- memory.md, permissions.md, cli-reference.md (relevant parts)
- headless.md, debug-your-config.md, data-usage.md
- settings-reference.md, env-vars.md (nearly all, S)
- agent-sdk/claude-code-features.md, agent-sdk/plugins.md
- agent-sdk/typescript.md (first 300,000 of 350,000 characters, S)

**GitHub, anthropics/claude-code, main branch (all S)**
- https://github.com/anthropics/claude-code/tree/main/mods
- https://raw.githubusercontent.com/anthropics/claude-code/main/mods/README.md
- https://raw.githubusercontent.com/anthropics/claude-code/main/mods/agents-md/README.md and `…/agents-md/hooks/register.ts`
- `…/mods/telemetry/README.md` and `…/telemetry/hooks/register.ts`
- `…/mods/privacy/README.md` and `…/privacy/hooks/register.ts`
- `…/mods/types/claude-code.d.ts` (first tenth only)
- https://raw.githubusercontent.com/anthropics/claude-code/main/CHANGELOG.md (2.1.355 back to about 2.1.277; older not read)

**Three web searches** on the add-on names. None returned anything on `cc-plugin-verbs`, `cc-plugin-flag` or `cc-plugin-flag-gate`.

## Could not find or confirm
- Any description of `flag` or `flag-gate`; any page naming `cc-plugin-verbs` in full.
- Public source for `verbs`, `flag`, `flag-gate` or `plugin-authoring`: the `mods` folder does not contain them.
- Whether the GitHub main-branch source matches the 2.1.355 build.
- No page failed to open. The limits were truncation and summarising, as marked.
- For the undocumented ones, the docs' own advice is to open `/plugin`, **Built-in** tab, in an interactive session and read each entry's details.
