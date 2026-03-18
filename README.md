# LLM Session Recovery Protocol

**Determinism in a stochastic environment: treating AI assistants as stateless processes**

External state management protocol for AI coding assistants (Kiro, Cursor, Windsurf, etc.).

---

## The Problem

Most issues with AI assistants stem from one illusion: we expect them to "remember". But LLMs are inherently stochastic — stateless executors with ephemeral context. One session crash, and you're re-explaining everything.

The solution isn't better memory. It's treating the assistant as a stateless process and managing state externally.

---

## Architecture

### Paradigm: External State vs Embedded Memory

Instead of cramming more context into the model or relying on IDE's built-in "memory", this protocol externalizes state. The model reads current state from files on every interaction.

This transforms the assistant from "smart conversationalist" into a predictable engineering tool.

### Components

**1. Operational Memory (`dev/temp/`)**

State is externalized into Markdown files, controlling the "hot working set":

```
dev/temp/
├── CURRENT_SESSION_TASKS.md          ← active session (50-150 lines max)
├── YYYY_MM_DD__PROMPT_HISTORY.md     ← event log of all directives
├── YYYY_MM_DD__SESSION_COMPLETED.md  ← archive of completed tasks
└── [artifacts]                       ← designs, reports, research
```

**2. State Machine (The Orchestrator)**

The task file isn't a TODO list — it's an execution state machine:

```
PLANNING → IN_PROGRESS → BLOCKED → COMPLETED
```

The agent must update status before each action. If a session crashes during `IN_PROGRESS`, the new session reads this file and continues from the exact line of code. No introductory questions, no lost focus.

**3. Automation (Hooks)**

Two hooks on `promptSubmit` event eliminate human error:

- **Logger Hook**: Automatically writes every prompt to history (100% audit trail)
- **Task Manager Hook**: Forces agent to sync external state (`CURRENT_SESSION_TASKS.md`) before generating response

---

## Why This Works

LLMs are mediocre at long-term planning but excel at following formal protocols and working with structured data. We don't "ask" the model to remember — we give it an external state carrier.

---

## Installation

### 1. Create structure

```bash
mkdir -p dev/temp .kiro/hooks .kiro/steering
```

### 2. Copy files

- `.kiro/hooks/prompt-history-logger.kiro.hook`
- `.kiro/hooks/session-tasks-reminder.kiro.hook`
- `.kiro/steering/SESSION_RECOVERY.md`
- `dev/prompt_logger.py`

### 3. Configure `.gitignore`

```
# Session recovery temp files
dev/temp/*_PROMPT_HISTORY.md
dev/temp/*_SESSION_COMPLETED.md
dev/temp/CURRENT_SESSION_TASKS.md

# Personal config (if using OPERATOR_PROFILE)
.kiro/steering/OPERATOR_PROFILE.md
```

### 4. Restart IDE

Hooks activate automatically.

---

## Usage

### First Prompt

Agent creates `CURRENT_SESSION_TASKS.md` with Status: `PLANNING` → parses intent → `IN_PROGRESS` → starts work.

### Session Crash

Agent reads `CURRENT_SESSION_TASKS.md` → checks Status → continues from first `[ ]` task.

### Task Switch

Agent overwrites `CURRENT_SESSION_TASKS.md` (old tasks already in `SESSION_COMPLETED`).

---

## Key Principles

### 1. CURRENT = active only (50-150 lines)

Completed tasks immediately moved to `SESSION_COMPLETED.md`. Agent sees only what's needed now.

### 2. Checkpoint = immediate [x]

After every significant action (fsWrite, strReplace, compile, test) → mark `[x]` in file. Crash can happen anytime.

### 3. Side tasks = 0.1, 0.2, 0.3

New prompt during `IN_PROGRESS` → don't overwrite file, add side task with 0.x numbering:

```markdown
- [x] 0.1 Fix typo in README (side task)
- [x] 0.2 Update dependencies (side task)
- [ ] 1. Write property tests (main task, IN_PROGRESS)
```

### 4. On crash: agent reads autonomously

Hooks may fail (crash, timeout). Agent must check `CURRENT_SESSION_TASKS.md` independently.

---

## Integration with Spec Workflow

If using spec-driven development (requirements → design → tasks):

- **Spec tasks.md** = source of truth (WHAT to do)
- **CURRENT_SESSION_TASKS** = working instrument (HOW to do)

Mark `[x]` in both: spec tasks.md first, then session.

---

## Results

**Before protocol**:
- Crash → context loss → re-explain → 15-30 min lost
- Task switch → forgot where stopped → another 10 min

**After protocol**:
- Crash → agent reads file → continues from exact point → 0 min lost
- Task switch → new `CURRENT_SESSION_TASKS.md` → old work archived

**ROI**: ~30-60 min saved per day for active AI assistant users.

---

## Compatibility

- **Kiro**: Native support (developed for Kiro)
- **Cursor**: Requires hook adaptation for Composer API
- **Windsurf**: Requires hook adaptation for Cascade API
- **Other IDEs**: Any system with hook mechanism

---

## File Structure

```
.
├── .kiro/
│   ├── hooks/
│   │   ├── prompt-history-logger.kiro.hook
│   │   └── session-tasks-reminder.kiro.hook
│   └── steering/
│       └── SESSION_RECOVERY.md
├── dev/
│   ├── temp/                          (gitignored)
│   │   ├── CURRENT_SESSION_TASKS.md
│   │   ├── YYYY_MM_DD__PROMPT_HISTORY.md
│   │   └── YYYY_MM_DD__SESSION_COMPLETED.md
│   └── prompt_logger.py
├── .gitignore
├── LICENSE
└── README.md
```

---

## License

MIT

---

## Mantras

**"PROMPT → HISTORY → PLANNING → WORK"**  
**"STATE MACHINE = DETERMINISM"**  
**"CHECKPOINT = UPDATE [x] IMMEDIATELY"**  
**"CURRENT = ACTIVE ONLY (50-150 lines)"**
