# SDD Template

Spec-driven development in six stages: **prd → spec → plan → tasks → execute → archive**. The written artifact is authoritative, the code is derived from it, and every stage has a human approval gate before the next one starts.

## Installation

Run the installer. From inside the project folder, or from anywhere, giving the folder:

```
python3 instalar.py
python3 instalar.py /path/to/project
```

The first thing it does is ask whether the project has cyclic work. Then it creates the folders, writes the skills, the templates, the agents, the lock, the project memory and `CLAUDE.md`, registers the lock in `.claude/settings.json` and reports what it created. No agent takes part in the installation. When it finishes, open a new Claude Code session in the folder: `CLAUDE.md`, skills, agents and lock only take effect in a session opened after the installation.

`CLAUDE.md` holds the behavioral guidelines that apply to every session. It is only created when the project does not have one yet: a `CLAUDE.md` that already exists at the root stays as it is.

The installer needs Python 3.8 or newer and nothing beyond the standard library: it downloads nothing, needs no network and depends on no third-party tool. `requirements.txt` exists to record that, and lists no package. The lock is also a Python script: Claude Code calls it through the `python3` command, which must be available on the machine in every session. Installer and lock were tested on Linux; on Windows, they were not.

**Updating.** Run in a folder where the method is already in place, the installer lists what it will overwrite and asks whether to update. On a yes, it overwrites the skills, the templates, the agents and the lock with the version it carries — whatever was changed by hand in those files is lost — and creates what is missing. It does not touch the artifacts in `.spec/specs/`, the project memory, `resources/` or a `CLAUDE.md` that already exists. With an execution round in progress it refuses and changes nothing: close the round through the `execute` skill and run it again. It also refuses if there is an artifact in `.spec/specs/` with the old name, `PDR-`: rename it to `PRD-` and run it again.

## What the installer delivers

`instalar.py` is a single file and the single source of the method: the text of each skill, each template and each agent, the blank memory, `CLAUDE.md` and the code of the lock are embedded in it, and that is where they come from, identical in every installation. A skill is a file: `.claude/skills/<name>/SKILL.md`, with `name` and `description` in the header and the instructions in the body.

The `description` is what decides when the skill fires, and all six state in writing that they fire only on explicit invocation by the user. That is the gate of the flow: a skill that fires because the subject came up starts interviewing, planning or executing without anyone having asked. That is why the text comes ready-made instead of being drafted at each installation.

```
project/
├── CLAUDE.md            the behavioral guidelines, read in every session
├── .claude/
│   ├── skills/          prd, spec, plan, tasks, execute, archive
│   ├── agents/
│   │   ├── revisor.md            audits the adequacy of the content, read-only
│   │   ├── revisor-premissas.md  checks the premises of the earlier stages, read-only
│   │   └── executor.md           runs one task at a time, the only one that writes code
│   └── hooks/
│       └── sdd_trava.py          the lock: denies promotion without a clean review
├── .spec/
│   ├── specs/           the artifacts of the feature in progress
│   │   └── archive/     one folder per finished feature
│   ├── templates/       prd, spec, plan, tasks, exec
│   ├── recibos/         the record of each review, written by the lock
│   └── shared/
│       └── memory.md      what carries across features
└── resources/           the root of the code
    └── archive/         only in a project with cyclic work
```

During installation, the first question is whether the project has cyclic work: the same task repeated from time to time over different files. If it does, the installer creates `resources/archive/`, where the files of the cycles already done are kept: when a cycle ends, you move that cycle's files there, and `resources/` is ready for the next one. The one who moves them is always you — no skill of the flow moves or archives anything there. In a project without cyclic work, `resources/` is fixed and the folder does not exist. Updating does not repeat the question: if the project came to have cyclic work, create the folder by hand. Not to be confused with `.spec/specs/archive/`, which keeps the artifacts of the features.

## The flow

Each stage runs, you check it, and only then does the next one start. None fires on the heels of the previous one, and none approves itself.

    /prd        leads the conversation and records the decision    → PRD-<NNN>
    /spec       researches, proves feasibility, specifies          → SPEC-<NNN>
    /plan       reads the code and designs the engineering         → PLAN-<NNN>
    /tasks      breaks it down into atomic tasks with checkboxes   → TASKS-<NNN>
    /execute    executes, in isolation, and records what happened  → EXEC-<NNN>
    /archive    archives the artifacts and records the feature's memory

The five artifacts live in `.spec/specs/` and carry the same `<NNN>` — the feature ID, asked of the user in the PRD and checked against the active **and** archived features before being accepted. The slug follows the same path: it is born in the PRD and repeated, unchanged, by every later artifact and by the archived folder.

## The ideas that hold the flow together

**Deciding and specifying are different things.** The PRD fixes the decision and the why; the spec fixes the how. A spec that decides what the PRD did not decide is a blocking finding — that is a new PRD, not a bigger spec.

**Feasibility before proposal.** The `spec` skill researches the internet before proposing: repository, official documentation, release notes, license. Opening the source is mandatory — nothing is cited from the search result alone. For each approach it lists what has to be true for it to work and confirms item by item in a source it opened. What cannot be confirmed becomes a declared risk or brings the approach down.

**Verification is born before the code.** Every step of the plan and every task carries the verification that proves it worked — in the task, a literal command — and the result that approves it. A step whose verification you cannot name is too big or poorly defined.

**Parallelism is derived, not wished for.** Two tasks only run together if there is no dependency between them, if they do not write to the same file and if they do not use the same resource. Writing to the same file is a dependency even without a logical dependency; and what the verification command writes — lockfile, cache, `dist/`, coverage — counts as a write. That is how you find out that running `install` in parallel was never parallel.

Derived, and still optional: the task file carries a `Paralelismo` (parallelism) field, which is born `não` (no) and only becomes `sim` (yes) if you release it in words. It governs dispatch, never analysis — the blocks keep being built and checked either way, because building the block is what proves the dependencies are right. Running in series is always safe; the field exists so that parallelizing is your choice, not the agent's default.

**Atomic is not tiny.** It is indivisible without losing value: a change that verifies on its own and would fit in one commit. Eight steps that are only worth something together were one.

**The ceremony does not pay off for everything.** The cycle is worth it for multi-session work, with invariants that cannot break, or work that will be resumed months from now. Trivial work stays out.

## Against contamination

The nightmare of the flow is the agent doing what nobody asked for. The defense has four layers, and it is literal.

**Isolation.** Every task runs in the `executor` subagent, even when it is the only one in the block. It receives the task's text — and, when the task has stopped before, the complement the orchestrator drew from the documentation — and nothing else: it does not see the PRD, the spec, the plan, the other tasks or the conversation. What is not written there does not exist for it. Whoever orchestrates does not execute.

**Literal scope statement.** Every dispatch ends with the same block, copied without adapting: only the listed files, no fixing what is wrong next door, no test, documentation, formatting or refactoring that was not requested, and a failing verification is a stop — never an adjustment of the verification. This is not decoration: without an explicit scope statement in the prompt, the rate of out-of-scope action in coding agents rises from close to zero to close to one in six.

**Proof by inventory.** Before starting, the execution records path, size and date of every file in `resources/`, and keeps that list in its own file. At the end of **each block** — not only at the end of the run — it compares. Everything that changed has to be in the union of the files declared in the executed tasks. The subagent's report is what it says it did; the inventory is what happened. What a tool writes on its own — cache, bytecode, a sync client's temporary file — is residue: it is noted and the run goes on. Contamination is code, data or a document changed with no task declaring it, and that one stops the run.

**The valve.** The executor will see wrong things that are not its own. It does not fix them: it records them in **Achados** (findings), with where it is and why it matters, marked as not executed. That is where the urge to fix becomes input for the next run instead of damage in this one. The `revisor` audits exactly that — a finding describing something in the same file the run changed outside the task is a disguised fix, and it is blocking.

## Execution does not ask

You approved the PRD, the spec, the plan and the tasks, and each one went through the reviewer. Execution exists to deliver what they decided, not to hand the decision back to you. During the run the orchestrator asks nothing: approving the task file authorized what is written in it, including the destructive commands and the spending, which the `tasks` skill lists separately at approval time.

A task that stops goes back to the documentation, not to you. If whoever executed it got it wrong, the task is dispatched again. If the defect is in the task — a wrong path, a missing instruction, a verification that fails because of the environment —, the orchestrator looks for the answer in the plan, the spec, the PRD and the memory, writes the complement and dispatches again, leaving the trail in **Desvios** (deviations). What stays pending is what no document answers, what would contradict the PRD or the spec, what depends on something only you have, and the task that stopped three times in the same run. And a pending task does not bring the run down: everything that does not depend on it runs to the end.

At the end comes a report and, if anything is left pending, a single batch: what happened, what changes in the delivery and the recommendation, in plain language, with the option of following all the recommendations. A question whose answer does not change the delivery is not asked.

## The reviewers

There are two subagents, both with `tools: Read, Grep, Glob`. The `revisor` checks the adequacy of the content: it reads the artifact and the template, looks for defects in a **closed list** and opens the sources the artifact cites, to see whether what is stated matches them. The `revisor-premissas` (premise reviewer) checks whether the artifact respects what was established before it. Both report by severity, never fix, never judge the merit of the decision, never comment on style, and they may — they should — answer `Nenhum defeito encontrado.` (no defect found).

The closed list is the point. A loose reviewer, with the mission of "seeing whether it can be improved", always finds something, because improvement is unlimited; the feedback becomes generic noise and around the third use you learn to ignore it. Each stage has its own list, with each defect named and the severity marked item by item: PRD with 8 items, SPEC with 14, PLAN with 15, TASKS with 22, EXEC with 20, ARCHIVE with 9. A stage that is not on the list it refuses instead of improvising a criterion.

And it works because it is blind: whoever wrote the artifact had the whole conversation in context, and for that reason cannot see what is missing. The reviewer does not receive the conversation, only the files — which is the condition of whoever will read it a year from now.

**The review is a loop, and it only ends clean.** The skill fixes the blocking and serious findings and calls both reviewers again, in fresh invocations, until both return zero blocking and zero serious findings on the same version of the file. There is no maximum number of rounds, and before that nothing is delivered: the skill does not ask for your review and does not promote the `Status`, because there is no point in presenting to the author an artifact that is known to be defective. In the archiving the loop is the same, only with `revisor`.

What the skill cannot fix on its own reaches you as a question or as a block, never as an artifact with a defect inside. There are up to three cases: a finding that depends on an answer from you; a finding that came back after being fixed; and a finding that originates in the source artifact — that one blocks the stage until the source is fixed, because the skill does not edit an artifact that has already been approved.

In the execution, the reviewer audits the log, not the run: a log that records a failure faithfully is correct; the wrong one is the log that hides it. A fact the log cannot undo — violated order, an installation done by the executor, a swapped command — goes to **Desvios** (deviations) with what the orchestrator did to keep the delivery valid, and the loop closes without waiting for you. What becomes a pending item is contamination, a delivery that contradicts the PRD or the spec when the documentation does not say how to fix it, and a finding that comes back after being fixed; the run only closes as `concluída` (completed) with no pending item open.

Severity belongs to the item, not to the reviewer: each item on the list carries its own, so that zero blocking and zero serious is the same criterion in every round. An observation stays outside the loop: it reaches you, and you decide.

**The premises.** It is from stage to stage that the feature turns into something else without anyone having decided so. That is why the `revisor-premissas` checks each artifact against everything that came before it: the PRD against the original request, kept in the PRD itself in your own words; the spec against the PRD; the plan against the PRD and the spec; the tasks against the PRD, the spec and the plan; and the execution log against all four. It reports a premise that is contradicted, not covered or weakened, an addition nobody asked for, and an invasion of what was left out of scope — unless the artifact itself records the deviation. In the execution, recording is not enough: a deviation the documentation does not say how to fix becomes a pending item and waits for your answer. A case nobody reproduced, and a limit no program could overcome, are noted in the log and do not become a question.

## The lock

Instructions get forgotten: a long session loses the text of the skill, and the artifact ends up approved in a version no reviewer has read. That is why the review does not depend only on the agent obeying. The lock is a script that Claude Code calls on its own, through project hooks, and that the agent has no way of skipping.

When a reviewer finishes, the lock writes a receipt with the verdict and the fingerprint of the version it read. When the agent tries to promote the `Status` of an artifact, the lock checks: without a receipt of zero blocking and zero serious findings from both reviewers for the exact content of the file, the edit is denied. Only what changes at approval and during execution is left out of that check: `Status`, `Aprovado por`, the boxes and the Progress line. And if the agent tries to end the turn with an artifact promoted without a clean review, it hands the turn back to the agent, saying what was missing and telling it to reread the skill. It also warns, once, when the agent asks for your approval and the artifact it is working on has changed since the last review; that warning is a reinforcement, and the guarantee remains the denied promotion.

## The gates

Every artifact carries `Status` at the top, and it is that field, not the memory of the conversation, that the next stage reads. The PRD is born `proposto` (proposed) and the spec requires `aceito` (accepted); the spec is born `rascunho` (draft) and the plan requires `aprovada` (approved); and so on.

The one who promotes is the skill itself, **after** the user approves in words. Never on its own, never treating silence as approval. An artifact that arrives with its status already advanced and no record of the approval is a blocking finding in every stage.

Approval is not a lock: an approved artifact is fixed by reopening it. In the first four stages, invoking the skill when its artifact already exists is a reopening — the `Status` goes back to the initial one, the fix goes through the reviewer's loop and through your approval again, and the later artifacts of the feature go back to `rascunho`, because they were written on top of what changed. Once execution has started, only the plan and the tasks reopen, with the run closed, and what has already been executed is not rewritten: the fix comes in as a new step or a new task. Changing the decision or the spec with code already written is a new feature. A change you ask for during review, instead of approving, also reopens the loop.

## What carries across features

`.spec/shared/memory.md` is the project's memory and the only file that is not cloned: it is filled in place, by `archive`, entry by entry, and only with your yes. Vocabulary, stack and pinned versions, conventions, invariants, limits and policies, permanent decisions, **paths already tried** and known pitfalls.

The PRD, the spec and the plan read it before any question, and what is there is not rediscussed at every round — contradicting it is a finding to report, not a choice to make. A section with fields between `<>` is empty: a placeholder is not a convention, not an invariant and not a decision.

At archiving, `archive` rereads what the feature taught and proposes what goes up. There is a single criterion: **does it hold for the next feature?** If it holds only for this one, it stays in the README of the archived folder. You approve entry by entry, and `archive` writes. Filling the memory with dead detail is the fastest way to make everyone stop reading it.

## Archiving

`archive` does not touch `resources/`. It checks the closing gate — log `concluída`, artifacts approved, every box checked, except that of a task you accepted as not done, and no pending item open —, **moves** the feature's artifacts from the root of `.spec/specs/` to `.spec/specs/archive/<NNN>-<slug>/`, writes there the README with the feature's memory, and proposes what goes up from it to the project's memory. It deletes nothing.

An abandoned feature is also archived, with fewer artifacts than the five, as long as the README of the folder records why it was abandoned and which stages never existed. Abandonment with a trail is legitimate; silent abandonment is not.

## Recovery

The execution refuses to start if there is already a run in progress — two orchestrators on the same feature corrupt each other's work. But a log in `Status: em execução` (running) with no live run is a **dead** run, not a run in progress: the skill shows the log to the user, asks for confirmation that nothing is running and, with the yes, closes that line as `interrompida` (interrupted) and resumes, skipping the tasks already checked. The trail of an earlier run is never erased — resuming adds a line to the Rodadas (runs) table.

That is why the `executor` checks state before acting: before creating, whether it already exists; before changing, whether it is not already as it should be. A task may be re-executed after an interruption, and running twice cannot duplicate anything.

## The rule almost everyone breaks

During execution you will discover that a step was wrong. When the error is in the path — a file, an instruction, a command — and the document above says what is right, the execution works around it and leaves the trail in the log. When no document says what is right, **stop and go up**: reopen the plan or the tasks, fix it there and redo what depends on it — and, if what does not hold is the PRD's decision or the spec, that is a new feature, not a patch. Fixing it directly in the code "just this once" is the exact point where SDD becomes dead documentation — and then you have paid the overhead without getting the benefit.
