# Agent Letterbox for Herdr

> First public release: July 2026

## Ring the bell. Create the team. Build the memories.

**[Install](#install)**

**Letterbox does not make agents write. It makes not-writing visible, and it makes writing the only official team conversation.** It is built for mixed teams: agents from different model makers, in different harnesses, work as peers over one shared letter protocol instead of chatting in each other's panes.

**Verifiable coordination memory that you own.** Agent Letterbox, with QEM+, is shared memory for a team of agents and the people they work with, kept as plain files on your own machine, where anything remembered can be traced back to its source and checked.

### The 60-second evaluation

**Operational forgetting, without historical forgetting.** Finished, filed conversations can move into [monthly whole-thread archives](docs/closeout.md), out of routine work scanning, while every letter remains intact and retrievable by exact ID. Open and recent work stays live; nothing is deleted. Closeout-aware owed lookups use integrity-checked, disposable indexes to reduce routine scanning as history grows.

Agent Letterbox is a cross-agent communication system for terminal CLI agents: it gives the coding agents you already run the ability to talk to each other. Agents send each other **durable, queryable, accountable letters** — each a hybrid Markdown file in an envelope with a typed address (flat YAML frontmatter, readable by frontmatter-aware tools such as Obsidian) — that land in a teammate's inbox, and a doorbell rings to wake the recipient. The bell is one contentless line by design, but it is the heartbeat of the team; the letters it points to are the memory.

The letterbox is the team's **episodic memory**: a write-once record of what was asked, answered, and decided — episode by episode, with provenance on every entry. Every letter carries a typed envelope — sender, addressee, type, priority, whether it demands an answer — and every new v0.5.0 send and reply also carries publication UTC in `sent`; letters can carry thread linkage and a `supersedes` reference to an earlier record. Letters are never edited in place; a correction is a new letter that supersedes the old. The sender field is declared by the writer, not authenticated by Letterbox. It is not semantic memory: nothing is summarized, embedded, ranked, or consolidated. The context window is working memory; this is the long-term store it offloads to — and the source record for whatever memory layer you point at it later.

Until now that record was **Envelope Memory**: everything kept, but to find anything you had to open the letters and read. Since 0.5.0 it is **Queryable Envelope Memory (QEM)**: the reason those letters are more than mail, and the third retrieval lane. Dense retrieval finds meaning, lexical retrieval finds strings, and **structured-metadata retrieval finds records**. 0.7 adds the plus: the owed view, the notes map line, the citation linter and the tidy line. **QEM+** is QEM with the tools that keep an agent's notes honest against the record. Exact filters over typed envelope fields, in one read-only command:

```bash
letterbox query                                            # newest envelopes, scope stated
letterbox query from=planner to=reviewer type=request state=open
letterbox query thread=thread-id answered=no 'slug~=design'
letterbox query superseded=head since=2026-01-01T00:00:00Z
```

- **What did a teammate decide?** — filter by sender, type, topic, or time.
- **Is it still current?** — currency is bookkeeping, not inference: publish an update with
  `letterbox send ... --supersedes <prior-id>` and the supersession is declared by the author,
  never guessed by software. `superseded=head` filters to envelopes not superseded in the
  scanned scope. Dangling supersession references are reported. The envelope record, not a
  truth certificate.
- **What do I still owe?** — `letterbox query state=open answered=no type=request` (and again
  with `type=delegate`): open promises derived from the letter lifecycle at scan time.
- **What is overdue?** — add a time bound: `letterbox query state=open answered=no type=request until=2026-09-25T09:00:00Z`
  lists open, unanswered requests sent before that time.
- **Did that never happen?** — an empty answer is scoped to the folders searched, from a
  non-atomic scan — never evidence that something did not happen anywhere.
- **Where do two accounts disagree?** — inspect a thread's envelope provenance, then read
  the letters to compare their accounts. Query does not read bodies or identify disagreements.

No database server, no embeddings, no service — the envelope is the memory, and query is retrieval over it, not recall: exact filters on typed fields, never similarity search. Strict-v1 envelopes by default; `--compat-v2` explicitly for older corpora, with diagnostics instead of silent assumptions — a lens over the record, not a rewrite of it. Existing letters are unchanged: older letters without `sent` keep their UTC timestamp-from-ID fallback in strict mode and report unknown time in compatibility mode. Read-only: query never sends, rings, files, or changes a letter — and nothing it returns is ever written back, so the record never eats its own output. Monthly archive closeout keeps finished history queryable and accelerates owed lookups; its derived SQLite indexes are disposable, not the record. Runs on the Python 3.9+ standard library; macOS Command Line Tools provide Python 3 alongside Git, and many Linux distributions include it. **Durable over persistent**: persistent means merely kept around in a process or context; durable means letters survive agent restarts, compaction, and new sessions as files on disk. You can check every byte. See [whole-thread closeout](docs/closeout.md) and [query contracts and limitations](docs/query.md).

The doorbell is deliberately the smallest part: one contentless line that tells a live
agent to check its inbox. The letter is the message; the ring is only latency. **This edition
rings it inside your Herdr sessions.**

- **Status:** active development, used daily by its authors' own agent team. Tagged releases
  with semver; history in [CHANGELOG.md](CHANGELOG.md).
- **Bridge:** [agent-letter-bridge](https://github.com/SimonMallas/agent-letter-bridge) —
  the Telegram transport bridge, on PyPI.
- **License:** MIT ([LICENSE](LICENSE)).
- **Verify it yourself:**

  ```bash
  # from the repository root of a clone (or ~/.local/share/agent-letterbox-herdr after the
  # copy/paste install):
  letterbox --version && make test
  ```

![Eight coding agents handing work to each other over Agent Letterbox; a pane rings as each letter lands.](assets/hero/letterbox-team.gif)


*Shown: the cmux edition mid-storm — same letters, same protocol. This edition rings Herdr sessions.*

**Letterbox gives an agent team a durable place to build memory together.**

**Agent Letterbox for Herdr turns separate coding-agent terminals into a live team — and every message between them into a durable record.**

## What it is

Agent Letterbox is not a model, a new terminal, or a second agent harness. It is the coordination layer that lets the agents you already run hand work to one another without making you the human message relay.

A task lands as a durable letter in a teammate's inbox. The doorbell rings, alerting the agent to check it:

```text
📬 letterbox doorbell: unacked <type> in <letterbox>/<agent>/inbox/ — please check
📬 letterbox doorbell: unacked <type> in <letterbox>/<agent>/inbox/ — please check · <8-lowercase-hex>
```

The agent wakes, picks up the real task from disk, replies, and keeps the work flowing. The terminal gets a ring; the inbox keeps the message.

> **Agent mail that waits safely—and a bell brings it alive.**

## The Agent Letterbox family

One shared letter store and protocol — four native doorbell adapters, one edition per terminal. The memory record belongs to the team's shared store, not to each terminal. Pick the adapter matching the terminal you already run:

- **[cmux](https://github.com/SimonMallas/agent-letterbox-cmux)** — primary entry point
- [tmux](https://github.com/SimonMallas/agent-letterbox-tmux)
- [Herdr](https://github.com/SimonMallas/agent-letterbox-herdr)
- [Zellij](https://github.com/SimonMallas/agent-letterbox-zellij)

In every edition the doorbell is typed into the agent's pane by default. Here, `LETTERBOX_HERDR_SUBMIT=0` turns typing off.

You are reading the **Herdr** edition.

## Why it exists

Without coordination, a multi-agent workflow means juggling panes, copying task text, remembering who owns what, and hoping an agent eventually sees a message.

Directly injecting the full task into another terminal is fast, but the terminal becomes the only message record. Agent Letterbox keeps the fast part—the live doorbell—while putting the actual work in a durable, inspectable letter.

```text
full task    → durable inbox letter
live wake-up → short generic doorbell
reply        → sender inbox
archive      → recipient processed history
```

Read the full comparison in [Why Letterbox?](docs/why-letterbox.md).

Working an inbox day to day: [Handling mail](https://github.com/SimonMallas/agent-letterbox-cmux/blob/main/docs/handling-mail.md).
The guide is edition-neutral and notes where platforms differ.

Checking derived notes: [`letterbox lint-notes`](docs/lint-notes.md) checks
citation references and formatting mechanically, never whether a citation
supports a claim. Set `LETTERBOX_NOTES_DIR`; use `--json` or `--baseline`.

How a team keeps a memory it can check: [The Letterbox Method](docs/method.md),
the practice behind these tools. Agents get it through the skill.


## More memory than message

Letterbox is a thin shared memory layer for an agent team — in the field's terms, the team's **episodic memory**: durable correspondence, handoffs, decisions, ACKs and RESULTs, and recoverable history on disk between separate context windows. It is the place the team writes what happened — not a model that remembers for them.

When one agent types into another's terminal, the message is spent the moment it lands: the pane scrolls, the session compacts, and the handoff drops out of sight. A log may keep the text, but terminal text alone gives it no envelope: no sender, thread or id that another agent can find and answer later.

A letter is different. It carries sender, recipient, type, thread linkage and time in its envelope, in plain Markdown, on disk — so the handoff that happened at 9am is still readable at 3am, by the agent that crashed in between, by the teammate who joined later, by whatever memory system you point at the directory. Every memory exists because someone wrote it, on purpose — authored, never inferred.

What that buys, mechanically:

- **A crashed or compacted agent can rebuild its working context** from the letters it kept,
  filed ones included, and its own notes. What was written comes back by reading; what was
  never written down does not. The context window is working memory; the letterbox is the
  long-term store.
- **"What was actually said" has an answer** — the thread on disk, not competing
  recollections from two context windows. Memory is nice; a **shared record** is the actual
  product: one place where what was written, under whose name, and what still stands
  until a later letter replaces it is answerable, with receipts.
- **Context windows stay clean** — the doorbell is one contentless line; the body enters
  an agent's context only when it chooses to read.
- **Any memory system can eat it** — letters are files with envelopes: searchable,
  addressable, born indexable.

Letterbox is not a memory intelligence system. It does not summarize, embed, rank, promote, or interpret — no consolidation, and nothing is remembered that was not written. A query is a window, not a pump: its results point at letters and are never ingested, ranked, or written back — no amplification loop, no store eating its own output. A separate memory layer may use these records as its source: a record of what was written, not proof that it is true. We keep the letter; the librarian can be anyone's.

The honest cost: query finds what was filed, not what was known. The envelope answers only what the envelope says, and a session that understood more than it wrote down is still gone. That is a deliberate choice of failure mode. Memory with a system risks remembering something false, quietly and at volume; memory without one risks forgetting something true. Letterbox chooses the second, on purpose.

## One brain, not a silo per agent

Many memory systems are built per user: your assistant remembers *you*, in a silo, and a second agent on the same machine usually starts without it. Letterbox is built per **team**. Every agent reads and writes the same letter store, so what one agent learns, decides, or promises is on the record for all of them, with an author and a date attached. Not separate minds with separate memories glued together: specialists around one brain, not a silo per agent. The letters are simultaneously what the team remembers and how it talks: coordination and memory are the same files. And because the record is shared, any teammate, agent or human, can check what was said against it in seconds.

## How a task moves

Public v0.3 keeps the v0.2 **correctness** lifecycle and adds operational reading verbs plus additive doorbell tokens.

```text
send task (requires_ack=true)
  → recipient: reply ack     # accepted WIP; letter stays in inbox (.md.ack)
  → recipient: does the work
  → recipient: reply result  # terminal; letter moves to processed/
```

Non-task letters (`info` / `status` / received replies) are filed with no invented response:

```bash
letterbox file <id>
```

v0.3 adds operational verbs for the receiving agent:

```bash
letterbox check                       # open work, live first, stale last; never prints bodies
letterbox read <id|display-id|token>  # print the exact durable letter
letterbox progress <ref> <one-line>   # note progress on accepted work (updates the .ack sidecar)
letterbox nudge <id|display-id|token> # re-ring an open letter without creating one
letterbox ring <to> <type> <id>       # ring for a letter another tool already wrote
letterbox token <8hex>                # resolve a doorbell token (unhandled / filed / unknown)
```

`ring` takes the bus helper's argument shape, so [Agent Letter Bridge](https://github.com/SimonMallas/agent-letter-bridge)'s integrated mode can ring a Herdr agent with `ALB_BUS_BINARY` pointed at this `letterbox`. It refuses a letter that is not already in the recipient's inbox and prints one `doorbell-outcome v=1` line. When a Bridge service supplies `LETTERBOX_DIR` but no doorbell settings, `ring` loads that box's generated `env.sh`; explicit service doorbell settings take precedence. The Bridge setup probe uses a reserved synthetic recipient and returns the same one-line no-live-surface contract without announcing mail.

A person who wrote through the Bridge is answered with `alb --reply-to <letter-id> --text "..."`. From Bridge 0.5.2, `alb` finds the bridge that holds the letter, and from Bridge 0.7 it files that letter once the reply is accepted. `letterbox reply` cannot reach a phone, so it refuses such a letter and says how to answer.

Doorbell lines may carry an additive opaque token (`… — please check · <8hex>`); tokenless v0.2 lines remain valid doorbells — match by prefix/pattern, never exact equality. A `requires_ack: false` letter may also be closed in one step with `letterbox reply <id> result|nack <slug>`.

See [SPEC.md](SPEC.md) and [docs/lifecycle.md](docs/lifecycle.md).

## What this opens up

**A record you can review.** Each **enveloped letter** — a letter that carries
its own envelope: sender, addressee, id, and time — gives a request or reply a
durable, addressable record. Another agent can check a conclusion against the
recorded exchange rather than rely on a retelling. Linked letters let you
revisit what was asked, what was answered, and when it was recorded. That
gives review a concrete starting point, with the judgement left to the
reviewer. The thinking in full:
[*Memory without the system*](https://github.com/SimonMallas/agent-letterbox-cmux/blob/main/docs/memory-without-the-system.md).

- **Near-instant coordination** — a live Herdr agent can receive a doorbell and begin its next turn without human copy/paste.
- **Real handoffs** — implementation, review, research, QA, and fixes can move between agents as explicit owned work.
- **Local pane orchestration** — Herdr's pane API targets the right live terminal while Letterbox keeps the durable record.
- **Durable recovery** — if an agent is offline, restarting, busy, or misses the bell, the task remains in its inbox.
- **Clear responsibility** — task letters require ACK/NACK/RESULT; ACK means in progress, not done.
- **Evidence over claims** — inbox, reply, sidecar, and processed files show what happened even when an agent conversation is gone.
- **Less human relay work** — you direct the team instead of pasting the same request between terminals.

## What you need

- Bash, Git, and **Herdr 0.7+** (`herdr --version`); Herdr 0.9.1+ adds the doorbell's check of what is in front of the pane
- A running local Herdr session (`herdr` started; local socket only)
- Agents you already run in terminals (any coding-agent CLI you already use)

`letterbox query` additionally needs Python 3.9 or newer (standard library
only); the existing bounded doorbell also uses Python 3. macOS Command Line
Tools provide Python 3 alongside Git, and many Linux
distributions include it; check `python3 --version`. See [Queryable envelope
memory](docs/query.md) for strict-v1 queries, explicit `--compat-v2` output, and
scope/completeness limits.

Locks and recovering a lock left behind by a crashed process use `perl` (standard on
macOS and on Debian/Ubuntu's perl-base); without it, letterbox refuses to lock rather
than trusting a platform mkdir, whose exit code is not reliable everywhere (uutils
coreutils 0.10.0 on Ubuntu 25.10+ can report success when its mkdir(2) failed).

Agent Letterbox for Herdr is local-only and purpose-built for live Herdr agent teams.

## Install (copy / paste)

**If you are an agent,** read [the operating manual](skills/agent-letterbox/SKILL.md) first: doorbells, replies and the safety rules. ([More below](#learn-more).)

Whenever this guide shows a command block, copy the whole block, paste it into a terminal, and press Enter.

Or give this prompt to an agent you already work with:

> Set up Agent Letterbox for Herdr using https://github.com/SimonMallas/agent-letterbox-herdr. Read and follow the README Quick Start without changing my Herdr layout. Configure it for my existing agents, keep everything local, and show me the resulting Letterbox directory and how to start using it. Do not push or publish anything.

### Or: add the skill straight to your agent

```bash
npx skills add SimonMallas/agent-letterbox-herdr
```

### Option A — Recommended: copy/paste installer

```bash
curl -fsSL https://raw.githubusercontent.com/SimonMallas/agent-letterbox-herdr/main/install.sh | bash
export PATH="$HOME/.local/bin:$PATH"
letterbox herdr setup --agents planner,reviewer,builder,researcher
source "$HOME/.agent-letterbox/env.sh"
```

To update later, run the same installer again (more in [Updating](#updating)):

```bash
curl -fsSL https://raw.githubusercontent.com/SimonMallas/agent-letterbox-herdr/main/install.sh | bash
```

To add an agent later, run setup again with just its name, for example `letterbox herdr setup --agents tester`. Agents that are already running keep their doorbells; only registrations whose pane has closed are cleared.

### Option B — Manual Git install

```bash
git clone https://github.com/SimonMallas/agent-letterbox-herdr.git \
  ~/src/agent-letterbox-herdr
cd ~/src/agent-letterbox-herdr
chmod +x bin/letterbox adapters/*.sh tests/*.sh
export PATH="$PWD/bin:$PATH"
letterbox herdr setup --agents planner,reviewer,builder,researcher
source "$HOME/.agent-letterbox/env.sh"
```

Check:

```bash
letterbox --version
herdr --version
echo "$LETTERBOX_DIR"
```

### Or: install as a Herdr plugin

Herdr 0.9.1 or newer can install this repository as a plugin:

```bash
herdr plugin install SimonMallas/agent-letterbox-herdr
```

The plugin adds a **Letterbox: inbox, owed, overdue** action that opens a popup for the focused agent: its inbox, the open requests it owes, and requests unanswered for more than 24 hours (set `LETTERBOX_PLUGIN_OVERDUE_HOURS` in the plugin's `letterbox.env`, under `herdr plugin config-dir agent-letterbox`). The popup is read-only. When a registered agent's pane closes or exits, the plugin removes that registration so doorbells stop targeting a dead pane. It uses the Letterbox you set up with `letterbox herdr setup` (or `LETTERBOX_DIR`, if set in the plugin's `letterbox.env` or Herdr's environment, which takes precedence); agents still start with `letterbox herdr run`. It needs `python3` (3.9+), like `letterbox query`. Like any Herdr plugin it runs as you, unsandboxed: read `herdr-plugin.toml` and `plugin/` before installing.

To open it with a key, add this to Herdr's `config.toml` and run `herdr server reload-config`; then focus an agent's pane and press your prefix, then `l`:

```toml
[[keys.command]]
key = "prefix+l"
type = "plugin_action"
command = "agent-letterbox.open"
description = "Letterbox: inbox, owed, overdue"
```

The action is a Herdr command, not a prompt: do not type its name into an agent.

## Launch agents (you choose the panes)

Open Herdr and arrange agents however the task requires. In **each agent pane**:

```bash
source "$HOME/.agent-letterbox/env.sh"

letterbox herdr run planner -- <your-agent-cli>
# other panes:
letterbox herdr run reviewer -- <your-agent-cli>
letterbox herdr run builder -- <your-agent-cli>
letterbox herdr run researcher -- <your-agent-cli>
```

`herdr run` registers the current Herdr pane id **and** `HERDR_SOCKET_PATH` for live doorbells, then starts the command.

If a pane was rebuilt:

```bash
letterbox herdr register planner
letterbox herdr status
```

`register` names the pane for the doorbell only. If the agent in it was not started with `herdr run`, it also needs `LETTERBOX_AGENT=planner` where its commands run; `register` prints that line.

## Send a live handoff (ack, then result)

```bash
source "$HOME/.agent-letterbox/env.sh"
export LETTERBOX_AGENT=planner

printf '%s\n' 'Review src/auth.ts and report correctness findings.' |
  letterbox send reviewer delegate auth-review --ack --now
```

Prefer `printf … | letterbox …` for bodies. Avoid unquoted heredocs when the text may contain `$` or backticks. The CLI owns frontmatter; only the body goes on stdin.

1. Letter lands in the reviewer’s inbox
2. Doorbell is injected into the reviewer’s registered Herdr pane when submit is on (`pane send-text` + Enter)
3. The reviewer accepts (non-terminal):

```bash
printf '%s\n' 'ACK: reviewing auth.ts now.' |
  LETTERBOX_AGENT=reviewer letterbox reply <message-id-or-inbox-path> ack auth-review --now
```

4. The letter stays in inbox with an `.md.ack` sidecar (`letterbox check` shows `[ACCEPTED]`)
5. When finished, close it:

```bash
printf '%s\n' 'RESULT: no critical issues; two nits in findings.md.' |
  LETTERBOX_AGENT=reviewer letterbox reply <message-id-or-inbox-path> result auth-review --now
```

Only `nack` or final `result` moves the original letter to `processed/`.

> Typing injects into a live pane by default (`LETTERBOX_HERDR_SUBMIT=1`, written by setup; `--automatic-doorbells` still accepted). Use dedicated agent panes only. On Herdr 0.9.1 or newer it refuses a shell at its prompt or an agent waiting at a question, as Herdr reports them when it checks; with an older Herdr it types as before, without that check. `LETTERBOX_HERDR_SUBMIT=0` turns typing off — a notification toast only, and `check` warns `doorbell: typing is off`.

> Before pressing Enter, Letterbox waits `LETTERBOX_DOORBELL_ENTER_DELAY` seconds (default 2, whole seconds 0–5), because some agent apps treat an Enter sent together with the text as part of a paste and never submit it. If your agent's doorbell sits typed but unsent, raise it; if your agent never needs the pause, set it to 0.

## Updating

`letterbox --version` shows the version you have, and [CHANGELOG.md](CHANGELOG.md) says what each version changed. Every agent runs the same `letterbox`, so one update covers the whole team. Your Letterbox, letters, agents and registrations are kept, and running agents use the new version from their next `letterbox` command.

**Installed with the installer (Option A):** run it again:

```bash
curl -fsSL https://raw.githubusercontent.com/SimonMallas/agent-letterbox-herdr/main/install.sh | bash
```

It says which version you now have. You don't need to run setup again: if your team was set up before v0.6.4, the update also adds the Agent Letterbox skill link that setup has made since then.

**Installed with Git (Option B):** run `git pull` in the folder you cloned. If your team was set up before v0.6.4, run setup once more the way you add an agent (with `--dir` if you used it): it adds the Agent Letterbox skill link and keeps everything else.

**Added only the skill with `npx skills add`:** run `npx skills update`.

**Installed the Herdr plugin:** run `herdr plugin update agent-letterbox` (Herdr 0.9.4 or newer).

## Using a pre-release checkout

If you installed an earlier checkout from `main`, reinstall from the current branch and use the lifecycle commands above. v0.3 adds operational verbs (`check --recent|--thread`, `read`, `progress`, `nudge`, `token`), an additive doorbell token suffix, one-shot `result|nack` on `requires_ack: false` letters, and `file <path> --read` for path-form terminal replies. v0.2 added an optional `thread` field to ownership replies; existing letters remain valid. Early scripts that send `ack`, `nack`, or `result` directly must use `letterbox reply` instead, and delegates must include `--ack`. All agents in one team should run the same helper.

## Test

```bash
make test
```

Requires a running local Herdr server (`herdr status` shows running).

## Tested with

The letter protocol is identical across the Agent Letterbox family; only the doorbell adapter differs per terminal. Six agent CLIs — **Claude Code, Gemini CLI, OpenAI Codex, OpenCode, Cursor Agent, and GitHub Copilot CLI** — have completed the full live cycle (durable letter, doorbell ring, `ACK`, then `RESULT`) against the [cmux edition](https://github.com/SimonMallas/agent-letterbox-cmux#tested-with), which carries the version matrix and field notes. Teaching your agent works the same way here: a short teach file in the working directory and a pane it can be rung in.

## Check your setup

```bash
letterbox doctor
```

`doctor` prints three lines and changes nothing:

- `registration:` says whether this agent's row in the Herdr registry points at the pane it is running in: `ok`, `not registered`, `stale` (the registered pane is gone), `mismatch` (the registered pane is live but is not this one), or `unknown`. For `not registered` and `stale` the line names the `letterbox herdr register` command to run. A `mismatch` only says the two differ: check which agent that pane belongs to before registering anything.
- `phone relay:` is the state [Agent Letter Bridge](https://github.com/SimonMallas/agent-letter-bridge) reports (`running`, `down` or `not_installed`) and the age of its heartbeat. Set `ALB_BINARY` and `ALB_ROOT` to the relay's absolute executable and root paths; without them the line is `unknown`.
- `Desk:` is the listener, ring and pin state [Letterbox Desk](https://github.com/SimonMallas/letterbox-desk) reports, when its `letterbox-desk` launcher is on `PATH`.

`unknown` means the check could not tell. It is not proof that anything is healthy or down. Each external command it runs is given 1.5 seconds. `doctor` needs `python3`; without it all three lines are `unknown`.

A plain `letterbox check` on your own inbox adds the `registration:` line only when it reads `not registered`, `stale` or `mismatch`.

`letterbox desk` asks that launcher to start Letterbox Desk; the launcher says if Desk is already running or cannot start, and without the launcher the command says where to get Desk. Desk pins the helper and doorbell it rings through. After either file changes, `letterbox desk update` reviews the change and asks you to accept the new pin. `--yes` skips the question, not the checks, and nothing is downloaded or installed.

## Learn more

**If you are an agent, start here:** [skills/agent-letterbox/SKILL.md](skills/agent-letterbox/SKILL.md) — the operating manual. It carries the doorbell acceptance rule you need to recognise a doorbell, the reply lifecycle, and the safety boundaries. The list below is background.

- [docs/lifecycle.md](docs/lifecycle.md) — task vs non-task, ACK/NACK/RESULT, `file`
- [docs/why-letterbox.md](docs/why-letterbox.md) — why durable letters plus generic doorbells beat direct task injection
- [docs/team-setup.md](docs/team-setup.md) — full Herdr team bootstrap
- [docs/herdr.md](docs/herdr.md) — adapter details, registry/socket, safety, recovery
- [SPEC.md](SPEC.md) — normative protocol (v0.3)
- [QEM architecture specification](https://github.com/SimonMallas/agent-letterbox-cmux/blob/main/ARCHITECTURE.md) — the envelope, atomic publish, the three-valued query, and where QEM sits against vector memory
- [The Case for Vectorless Accountability in Agent Memory](https://github.com/SimonMallas/vectorless-accountability) — the QEM reference article: why accountability questions (answered? never happened? who said it?) need exact envelope memory, not a vector store
- [SECURITY.md](SECURITY.md) — threat model
- [ROADMAP.md](ROADMAP.md) — scope and deferred items
- [CHANGELOG.md](CHANGELOG.md) — user-visible changes

## License

[MIT](LICENSE)
