# Research: a seat through the Claude command-line program (22 December 2026)

**What this is.** A paper study asked for by the lead on the owner's word of 22 December 2026 ("It would be nice to have the Claude CLI MCP door investigated, as I think it could be a solid way to play and easier than the desktop app for starting sessions smoothly."), made by a reader of the lead's from the program's public documentation as it stood that day and from the existing door's module, `freesail/agents/codex.py`. **Nothing was run and no code was written.** Every switch, name and behaviour below is the documentation's and is to be confirmed against the program installed on the owner's machine before a door relies on it; the study's own list of what must be confirmed is near the end. It is the ground for package 148's second part (a sibling of the door of section 19c of `docs/agents/Harness.md`); the record of the owner's word and of the terms is in `docs/dev/CarriedForward-M7.md`, section 5.

**On the terms (the study's ninth answer).** The owner read the lines quoted there and ruled on 22 December: "I don't see anything in the terms disallowing me to use the CLI to play my own game, which is the intent, and the same way I start sessions with the API or desktop app to play, except that the seat can be started without me having to go into the config and add a new line, or by the director, as with the API seats." And, the same hour, the door's limit: "I can see where the terms don't want you to serve other users with your own account or claude.ai account, and that is not the intent at all, nor should it be built as such, only that the Claude CLI should be able to be used by the player on their own account for their own play." The quotations reached the study through a page-reading tool in fragments; their wording should be checked on the pages themselves, which are listed at the end.

The study's text follows as its reader wrote it, but for one example of a model's name taken out (the repository names no model).

---

## The Claude Code CLI as a "door": what the documentation says

Nothing was run or written. I read `codex.py` and what a search showed of `Harness.md` 19c; its longest lines came back cut, so I have not read every promise there.

Facts are from the current docs unless marked **[inference]** or "not documented". Pages are named by short tags, listed at the end.

**Four findings matter most:**
- **`--bare`, the obvious isolated mode, cannot be used on a subscription.** It ignores the claude.ai sign-in and the long-lived subscription token.
- **A four-hour `stand_by` would be cut at 30 minutes by default.** A per-server `timeout` lifts this.
- **`--tools ""` is documented to disable all built-in tools and leave MCP tools alone.** An installed "mod" (a new kind of plugin) can still get past some deny rules.
- **The terms on third-party programs need the owner's own reading.** See answer 9.

## The table

| Part of `codex.py` | Claude CLI equivalent as documented |
|---|---|
| **Executable** (`codex.exe`) | `claude`. The native installer on Windows puts it at `%USERPROFILE%\.local\bin\claude.exe` [install]. An npm install also makes `claude.cmd` and `claude.ps1` launchers [install]. |
| **Sign-in check** (`codex login status`) | `claude auth status` prints JSON and exits 0 if logged in, 1 if not. `authMethod` is one of `none`, `claude.ai`, `oauth_token`, `api_key`, `api_key_helper`, `third_party` [cli]. |
| **Withheld environment** | At least `ANTHROPIC_API_KEY`, `ANTHROPIC_AUTH_TOKEN`, `ANTHROPIC_BASE_URL` and the `CLAUDE_CODE_USE_*` switches. Fuller list in answer 5 [auth, env]. |
| **`--ephemeral`** | `--no-session-persistence` (print mode only) [cli] |
| **`--ignore-user-config`** | No single equivalent that keeps the subscription sign-in. Nearest: `--setting-sources`, `--strict-mcp-config`, `--restricted`, `--safe-mode`. See answer 2. |
| **`--sandbox read-only`** | No equivalent flag found. The command sandbox is "Not supported" on native Windows [setup]. Confinement is by removing tools. |
| **`--skip-git-repo-check`** | Not documented; I found no such check described. |
| **Features off** (shell, hooks, plugins, multi-agent) | `--tools ""` for built-in tools; `--disallowedTools` by name; `--settings '{"disableAllHooks": true}'`; `--disable-slash-commands` for skills and commands [cli, perm] |
| **`approval_policy = never`** | `--permission-mode dontAsk` and/or `--permission-prompts none`, with `--allowedTools "mcp__freesail__*"` [headless, perm] |
| **`forced_login_method`** | Setting `forceLoginMethod: "claudeai"`. It blocks sessions that authenticate with a key, bearer token or helper [auth]. The settings index says it is allowed in "Any file" [settings-ref]; acceptance through `--settings` is not separately stated. |
| **Seat's command line** (`codex exec ... -c mcp_servers...`) | `claude -p` with `--mcp-config <file or JSON string>`, `--strict-mcp-config`, `--model`, `--output-format stream-json --verbose` [cli]. The docs give these pieces, not one recipe combining them. |
| **`required = true` for the server** | Not documented as a flag. The first `system/init` event lists `mcp_servers` with a status, and `mcp_server_errors` for skipped entries [headless]. |
| **`tool_timeout_sec`** | `timeout`, in milliseconds, in the server's own config entry [mcp] |
| **Opening words** | The prompt argument of `claude -p`, or standard input. The system prompt is separate [cli, headless]. |

## The ten answers

### 1. Starting an unattended session [headless, cli, loop, sessions]

- **Mode and formats.** `claude -p "..."` runs without a terminal interface. `--output-format` takes `text`, `json` or `stream-json`; `--input-format` takes `text` or `stream-json`. The overview says that to drive the loop from another language, you run the CLI as a subprocess with `-p` [overview].
- **Many tool calls.** Yes: "Claude continues calling tools and processing results until it produces a response with no tool calls." A text-only reply ends the run.
- **Turn limit.** `--max-turns`, print mode only: "No limit by default." `CLAUDE_CODE_MAX_TURNS` does the same [env]. `--max-budget-usd` caps estimated spend.
- **Reading it.** `stream-json` writes one JSON object per line on stdout:
  - `system` with subtype `init` is first, unless startup events precede it.
  - `assistant` and `user` messages follow, then `result`.
  - Check `is_error` as well as `subtype`: a failed sign-in or rate limit gives `is_error: true` with subtype still `success`.
- **Resuming.** `--continue`, `--resume <session-id>`, and `--session-id <uuid>` to choose the ID. Tool flags, `--mcp-config` and `--settings` are not restored and must be passed again.
- **Nothing kept on disk.** `--no-session-persistence`: "sessions are not saved to disk and cannot be resumed." `CLAUDE_CODE_SKIP_PROMPT_HISTORY=1` does the same in any mode. Neither page says that no other file at all is written; for example, `~/.claude.json` is created if it is missing.
- **Stopping.** SIGTERM exits with code 143 and leaves the turn unfinished. SIGINT ends the turn first. Success is 0 and failure non-zero. **How to stop it cleanly on Windows is not documented on the pages I read.** Closing stdin and stdout is described only for its effect on background work.
- **Its own window.** `claude "prompt"` starts an interactive session. How a launcher opens a new window is not documented. Most confinement flags are not marked print-only, but these points differ:
  - `--no-session-persistence`, `--max-turns` and `--permission-prompts` are print-mode flags.
  - A workspace-trust dialog appears, which `-p` never shows [perm].
  - MCP calls move to the background after two minutes. `CLAUDE_CODE_MCP_AUTO_BACKGROUND_MS=0` stops that [mcp, env].
  - The `EndConversation` tool appears on recent models and cannot be denied while other tools remain [tools].

### 2. Exactly one MCP server [cli, headless, perm, features, debug]

- `--mcp-config` loads servers "from JSON files or strings (space-separated)".
- `--strict-mcp-config` skips servers from `.mcp.json`, `~/.claude.json` or a plugin. The SDK's equivalent option also excludes claude.ai connectors [ts]. To stop connectors by name, set `ENABLE_CLAUDEAI_MCP_SERVERS=false` [env].

**Isolation options:**

| Option | What it does | The catch |
|---|---|---|
| `--bare` | Skips hooks, skills, commands, subagents, MCP discovery, auto memory and CLAUDE.md | "doesn't use your claude.ai login ... or the `CLAUDE_CODE_OAUTH_TOKEN` variable". Settings files are still read. |
| `--restricted` | Loads only managed settings and `--settings`; removes WebFetch and built-in tools that run commands; refuses `bypassPermissions` | Described as for "evaluation harnesses". CLAUDE.md, memory and subscription sign-in under it are not stated. |
| `--safe-mode` | Turns off CLAUDE.md, skills, plugins, hooks, MCP servers, custom agents and auto memory; "Authentication ... work[s] normally" | Whether a server passed with `--mcp-config` survives is not stated. |
| `--setting-sources` | Takes `user`, `project`, `local`. Leaving out a source leaves out its settings, CLAUDE.md, hooks, skills and subagents | "None of them" is documented only for the SDK (an empty list). An empty CLI value is not documented. |
| `CLAUDE_CONFIG_DIR` | A separate configuration directory | It also holds the credentials file, so it needs its own sign-in [auth]. |

- **Read whatever the setting sources say:** managed policy, `~/.claude.json`, auto memory (off with `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1`), and claude.ai connectors [features].
- **CLAUDE.md:** `CLAUDE_CODE_DISABLE_CLAUDE_MDS=1` stops all CLAUDE.md files [env].
- **Built-in mods:** `disableAllHooks`, `--bare` and `--safe-mode` do not stop them. One of them loads `AGENTS.md` [mods].
- **Approval.** Interactive sessions prompt before using a project's `.mcp.json` servers. `claude -p` "loads project-scoped servers without asking" [mcp]. The prompt is described only for `.mcp.json` servers, not for `--mcp-config` ones.

### 3. Confining the tools [cli, perm, tools]

- **`--allowedTools` does not restrict.** It only pre-approves. `mcp__freesail__*` approves one server's tools; a bare `mcp__*` allow rule is skipped.
- **`--tools`** restricts built-in tools: "Use `""` to disable all". It "doesn't affect MCP tools". With `ToolSearch` left out, MCP tools load upfront [mcp].
- **`--disallowedTools`** with a bare name removes the tool from the model's context. Do not use `"*"`: it removes every tool, and an allow rule cannot carve out an exception.
- **Permission modes:** `default` (alias `manual`), `acceptEdits`, `plan`, `auto`, `dontAsk`, `bypassPermissions`. **`dontAsk` alone is not enough**: file reads in the working directory and read-only shell commands still run.

| To deny | Tool names |
|---|---|
| Shell | `Bash`, `PowerShell`, `Monitor`, `REPL` |
| File writes | `Write`, `Edit`, `NotebookEdit` |
| File reads (the game's knowledge) | `Read`, `Glob`, `Grep`, `LSP` |
| Web | `WebFetch`, `WebSearch` |
| Other agents | `Agent`, `SendMessage`, `ListAgents`, `Workflow`, `TaskStop`; also `RemoteTrigger`, `CronCreate`, `ScheduleWakeup`, `Skill` |

`TaskCreate` and its siblings are a to-do list, not agents.

- **Agent teams** are off by default, and `-p` does not spawn teammates [teams].
- **Messages coming in.** A `-p` session can receive messages from the owner's other Claude sessions on the same machine. `crossSessionInbound: "refuse"` drops them [cross].

**Complete or best effort?**
- **Bare-name denial:** documented as complete ("removes the tool ... entirely, so Claude never sees it"), except `EndConversation`, which is absent from `-p` runs.
- **Path rules such as `Read(path)`:** "a best-effort attempt".
- **Shell pattern rules:** "isn't a security boundary" [debug].
- **Mods:** without managed settings, a `managed-mcp.json` file or a Team/Enterprise login, a mod the user installed can approve "some calls that a deny rule refuses". Mods run in `-p`. `disableAllHooks` or `--safe-mode` stops installed ones [mods].

### 4. The model [model, ts]

- `--model` takes an alias or a full name. Aliases "update over time"; to pin a version, use the model's full name.
- **Which model is answering:**
  - `system/init` has a `model` field.
  - Each `assistant` event carries the API's own message object **[inference: its `model` field names the model that wrote that message]**.
  - The final `result` has `modelUsage` per model. The docs say to "read the actual model" there, for retired-model substitution. It also counts subagents and internal calls, so it can hold more than one name.
- **It can change mid-session.** When safety classifiers flag a request, "the session continues on the fallback model".
  - A `model_refusal_fallback` event gives `original_model` and `fallback_model`.
  - Setting `switchModelsOnFlag: false` makes a flagged request in non-interactive mode end in a refusal instead.
  - `--fallback-model` and a saved `fallbackModel` setting can also switch the model.

### 5. Signed in, and with what [cli, auth, env]

- **The check:** `claude auth status`, exit 0, and `authMethod` equal to `claude.ai`. `oauth_token` is a listed value, but what sets it is not spelled out **[inference: a `claude setup-token` token]**. Exit code 0 alone does not prove a subscription.
- **Second check inside the stream:** `apiKeySource` in `system/init`. `none` means no API key, but it also covers bearer tokens and cloud providers.
- **Order of precedence:** cloud provider, `ANTHROPIC_AUTH_TOKEN`, `ANTHROPIC_API_KEY`, the `apiKeyHelper` setting, `CLAUDE_CODE_OAUTH_TOKEN`, Anthropic profiles and federation, and last the `/login` subscription. In `-p`, "the key is always used when present".
- **Variables a launcher could withhold:**
  - *Keys and endpoint:* `ANTHROPIC_API_KEY`, `ANTHROPIC_AUTH_TOKEN`, `ANTHROPIC_BASE_URL`
  - *Provider switches:* `CLAUDE_CODE_USE_BEDROCK`, `_VERTEX`, `_FOUNDRY`, `_MANTLE`, `_ANTHROPIC_AWS`, `_ANTHROPIC_GOOGLE_CLOUD`
  - *Profiles and federation:* `ANTHROPIC_PROFILE`, `ANTHROPIC_CONFIG_DIR`, `ANTHROPIC_FEDERATION_RULE_ID`, `ANTHROPIC_ORGANIZATION_ID`, `ANTHROPIC_WORKSPACE_ID`
  - *Provider keys and endpoints:* `ANTHROPIC_AWS_API_KEY`, `ANTHROPIC_FOUNDRY_API_KEY`, `ANTHROPIC_FOUNDRY_AUTH_TOKEN`, `AWS_BEARER_TOKEN_BEDROCK`, and the `ANTHROPIC_*_BASE_URL` family
  - *Model:* `ANTHROPIC_MODEL` and `ANTHROPIC_DEFAULT_*_MODEL`
  - *A different subscription credential:* `CLAUDE_CODE_OAUTH_TOKEN`
  - This is what I found, not a guaranteed complete list.
- A settings file's `env` block or `apiKeyHelper` can bring a key back, so withholding variables is not enough unless those settings are also left out.

### 6. How long a call may be held [mcp, env]

- **Overall:** `MCP_TOOL_TIMEOUT`, default about 28 hours.
- **Idle:** `CLAUDE_CODE_MCP_TOOL_IDLE_TIMEOUT`, default 30 minutes for stdio servers and 5 for network ones; `0` turns it off.
- **Per server:** `timeout` in the config entry "caps the whole call, even while the server reports progress". It also raises the idle window to match. `"timeout": 14430000` would correspond to the existing 14,430 seconds.
- **Progress notifications** reset the idle limit but not the overall one.
- **Backgrounding:** not in `-p`, unless `CLAUDE_AUTO_BACKGROUND_TASKS=1`.
- **Server startup:** `MCP_TIMEOUT`, 30 seconds.
- **Result size:** `MAX_MCP_OUTPUT_TOKENS`, default 25,000. Separately, text over 50,000 characters is saved to a file, and a seat with no file tool could not read it **[inference]**. The server can raise that per tool with `anthropic/maxResultSizeChars`, up to 500,000.
- **Images:** yes. For PNG, JPEG, GIF or WebP, "Claude sees the image inline", possibly scaled down. With persistence off, no copy is written to disk.
- **Description length:** tool descriptions loaded upfront, and server instructions, are cut at 4,096 characters.

### 7. The opening words [cli, headless]

- **First message:** the prompt argument, or stdin (piped input is capped at 10 MB).
- **`--append-system-prompt`** and **`--append-system-prompt-file`** add to the default prompt. The docs advise them when Claude "should remain a coding assistant".
- **`--system-prompt`** and **`--system-prompt-file`** "Replace the entire system prompt". Advised when "the surface, identity, or permission model differs from Claude Code's, like a non-coding agent". Replacing "drops all of the default prompt, including tool guidance and safety instructions, so you take responsibility".
- All of these work in both modes and can be combined.

### 8. Windows [setup, install]

- Needs Windows 10 1809 or later, 64-bit. It runs from PowerShell or Command Prompt; WSL and Git for Windows are optional. One of Git Bash or PowerShell must be present.
- **Native installer:** `%USERPROFILE%\.local\bin\claude.exe`. It updates itself in the background; `DISABLE_AUTOUPDATER=1` stops that.
- **npm:** `npm install -g @anthropic-ai/claude-code@latest` installs the same native binary. npm 12 skips the step that puts it in place, leaving a placeholder `claude.exe` that will not run.
- **WinGet:** `Anthropic.ClaudeCode`; its install path is not given on the pages I read.
- **Known trap:** an older Claude Desktop may register a `Claude.exe` that takes PATH priority over the CLI.
- **Differences:** no command sandbox; the `PowerShell` tool exists beside or instead of `Bash`; `Glob` and `Grep` are present by default (they are absent elsewhere); the SIGTERM/SIGINT text does not mention Windows.

### 9. Use and terms

Quotations only. The support article and consumer terms reached me through a page-reading tool in fragments, so check their wording on the page.

- **Counting** [support], banner of 15 June 2026: "We've paused the previously-announced changes to Claude Agent SDK usage." and "Claude Agent SDK, `claude -p`, and third-party app usage still draw from your subscription limits." The words "For now, nothing has changed" sit beside this. A newer banner (7 October 2026) concerns monthly API credits, used only with an API key.
- **Usage** [legal]: "Advertised usage limits for Pro, Max, and Ultra plans assume ordinary, individual usage of Claude Code and the Agent SDK."
- **Third parties** [legal]: "Anthropic does not permit third-party developers to offer Claude.ai login into their own applications, or to route requests through Free, Pro, Max, or Ultra plan credentials on behalf of their users."
- **Developers** [legal]: those "building products or services that interact with Claude's capabilities, including those using the Agent SDK, should use API key authentication".
- **Same section** [legal]: "Nor does it prevent an end user from signing in to the unmodified Claude Code binary with their own Claude subscription, including where a platform hosts Claude Code as described under *Can customers offer Claude Code in their products?* above."
- **Running it inside a product** [legal]: "preinstalling or running Claude Code in your products or services (e.g. in hosted sandboxes or other agent infrastructure) requires agreeing to our Commercial Terms of Service and complying with the conditions below". The conditions include that the binary is not modified, and that customers "may not remove, disable, or restrict any authentication method built into it".
- **Agent SDK note** [overview]: "Unless previously approved, Anthropic does not allow third party developers to offer claude.ai login or rate limits for their products".
- **Consumer terms** [terms], a listed prohibition: "Except when you are accessing our Services via an Anthropic API Key or where we otherwise explicitly permit it, to access the Services through automated or non-human means, whether through a bot, script, or otherwise."

I found no sentence that names this exact case: a local program starting the unmodified CLI unattended, on the owner's machine, under the owner's own sign-in. For such questions the legal page points to Anthropic's sales contact.

### 10. What changed lately

| Item | Version or date |
|---|---|
| `--bare` "will become the default for `-p` in a future release" (it would then ignore a subscription) | future |
| Idle limit applied to stdio servers; per-server `timeout` raises it | 2.1.203 |
| MCP auto-backgrounding | 2.1.212 |
| `-p` waits for `--mcp-config` servers before the first turn | 2.1.221 |
| Messages between sessions on native Windows | 2.1.234 |
| `--restricted` | 2.1.248 |
| `--permission-prompts` | 2.1.259 |
| `TaskOutput` tool removed | 2.1.277 |
| Images saved to file | 2.1.283 |
| `--bare` limits fully enforced | 2.1.286 |
| Mods on by default in the terminal | 2.1.287 |
| `-p` starts in Manual mode when nothing sets a mode | 2.1.302 |
| `manual` alias for `default` | 2.1.200 |
| Agent teams | experimental, off by default |
| Agent SDK and `claude -p` billing change | announced, then paused 15 June 2026 |

The newest version these pages mention is 2.1.353.

## To be confirmed on the owner's own machine against the installed program

Note: "`claude --help` does not list every flag, so a flag's absence from `--help` does not mean it is unavailable" [cli]. Some items therefore need a trial run, not only `--help`.

1. `claude --version`, and that the path found is the CLI and not the Desktop app or an npm launcher.
2. The exact JSON of `claude auth status` for the owner's sign-in, with and without the withheld variables.
3. That `--tools ""` survives being passed as an empty argument from Python on Windows, and that `tools` in `system/init` then lists only `mcp__freesail__*`. That list is the best single check of the confinement.
4. What `--setting-sources ""` does.
5. Whether `--restricted` or `--safe-mode` keeps the subscription sign-in and the `--mcp-config` server, and whether either loads CLAUDE.md, `AGENTS.md` or memory.
6. Whether `disableAllHooks`, `forceLoginMethod`, `switchModelsOnFlag` and `crossSessionInbound` take effect through `--settings` together. (`crossSessionInbound` and `disableAllHooks` are documented there; the other two are not shown.)
7. Whether the prompt can follow list-taking flags such as `--mcp-config` and `--allowedTools` without being read as one of their values.
8. That a `stand_by` call held past 30 minutes, and for the full four hours, returns.
9. The model ID in `init`, in each `assistant` message and in `modelUsage`, compared with the name given to `--model`.
10. How the process ends on Windows when stopped by its parent, and whether the game's MCP server ends with it.
11. What is left on disk after a run with `--no-session-persistence`.
12. Whether any mod or claude.ai-synced plugin loads (`plugins` in `system/init`).
13. What the session does when the subscription limit is reached mid-game.

## Pages cited

- [cli] https://code.claude.com/docs/en/cli-reference
- [headless] https://code.claude.com/docs/en/headless
- [loop] https://code.claude.com/docs/en/agent-sdk/agent-loop
- [sessions] https://code.claude.com/docs/en/sessions
- [mcp] https://code.claude.com/docs/en/mcp
- [env] https://code.claude.com/docs/en/env-vars
- [auth] https://code.claude.com/docs/en/authentication
- [perm] https://code.claude.com/docs/en/permissions and https://code.claude.com/docs/en/permission-modes
- [tools] https://code.claude.com/docs/en/tools-reference
- [features] https://code.claude.com/docs/en/agent-sdk/claude-code-features
- [debug] https://code.claude.com/docs/en/debug-your-config
- [ts] https://code.claude.com/docs/en/agent-sdk/typescript
- [model] https://code.claude.com/docs/en/model-config
- [settings-ref] https://code.claude.com/docs/en/settings-reference
- [mods] https://code.claude.com/docs/en/plugins/mods/overview
- [cross] https://code.claude.com/docs/en/cross-session-messaging
- [teams] https://code.claude.com/docs/en/agent-teams
- [setup] https://code.claude.com/docs/en/setup
- [install] https://code.claude.com/docs/en/troubleshoot-install
- [overview] https://code.claude.com/docs/en/agent-sdk/overview
- [legal] https://code.claude.com/docs/en/legal-and-compliance
- [support] https://support.claude.com/en/articles/15036540-use-the-claude-agent-sdk-with-your-claude-plan
- [terms] https://www.anthropic.com/legal/consumer-terms

**Limits of this study:** I read the environment-variables, settings-reference, model and TypeScript pages in part or through extracts, so "not documented" there means "not found in what I read". I did not read the Commercial Terms or the Usage Policy.