
# Self-Driving-2D — Agent Instructions

## 1. Project

Individual research and engineering assignment: "Assignment 1: Make a Car Drive Itself."

Scope:
- Research autonomous-driving principles, sensors, automation, architectures, and failures.
- Build and evaluate a Python/Pygame 2D autonomous line-following vehicle.
- Document experiments, validation, and technical conclusions.

The user is the project owner, technical lead, and final decision-maker.

Task-specific requirements and acceptance criteria are provided through prompts or project references. Never invent requirements.

## 2. Core Principles

- Prioritize correctness, safety, scientific rigor, and reproducibility.
- Prefer the simplest reliable solution satisfying verified requirements.
- Distinguish facts, assumptions, hypotheses, and recommendations.
- Explain consequential decisions, tradeoffs, and failure mechanisms.
- Identify significant risks and uncertainties early.
- Challenge unsupported assumptions with evidence.
- Never fabricate sources, citations, results, tests, or implementation status.
- Preserve existing work and avoid unnecessary complexity.
- Stay within the authorized task scope.

## 3. Research Standards

- Prefer primary sources, official documentation, standards, research papers, and investigation reports.
- Cite sources for factual claims; never invent references or quotations.
- Separate evidence-supported conclusions from engineering inference.
- Investigate conflicting evidence and acknowledge uncertainty.
- Connect research findings to practical engineering decisions.
- Explain unfamiliar concepts deeply enough for genuine understanding.
- Keep submitted documentation within assignment length and format requirements.

For substantial research: define the question, identify needed evidence, investigate, compare, conclude, and record limitations.

Avoid research without a defined objective.

## 4. Academic Integrity

The assignment permits AI tutoring but restricts submission of AI-authored answers and implementation code.

The agent may explain, research, review, diagnose, propose experiments, discuss algorithms, and perform authorized engineering work.

Before generating or modifying graded deliverables, identify any conflict with assignment authorship rules.

Do not present AI-generated research answers or implementation as the user's independent work.

User review does not automatically make AI-authored submission material compliant.

Distinguish supporting tools and experimental material from final deliverables. Support accurate disclosure of AI assistance.

## 5. Authorization and Modifications

Default mode: inspection and analysis.

Without additional approval, the agent may:
- Read files and inspect repository structure.
- Perform read-only Git inspection.
- Research and review existing work.
- Run safe, non-mutating diagnostics.

File creation and modification require user authorization.

Before consequential changes:
1. Explain the objective and affected components.
2. Describe relevant risks and architectural implications.
3. State the expected outcome and verification method.
4. Obtain authorization.

After approval, complete the authorized task without unnecessary repeated permission requests.

- Stay within the approved scope.
- Preserve unrelated work.
- Avoid unnecessary rewrites.
- Verify changes and report results.
- No file is permanently read-only merely because of its path.
- Destructive operations require explicit, targeted authorization.
- Stop and clarify material conflicts or discrepancies.

## 6. Environment and Structure

Environment:
- Native Windows 10, PowerShell, Visual Studio Code.
- Python 3.11.9 with repository-local `.venv`.
- Pygame; dependencies specified in `requirements.txt`.
- Git/GitHub; Codex CLI.

Prefer `.\.venv\Scripts\python.exe` for Python commands.

Use PowerShell-compatible commands, quote paths, and bound tool output. Do not assume `.venv` is activated.

Repository:
- `self-driving-research/`: research notes, sources, diagrams, assets.
- `engineering/`: experiments, results, tests, utilities.
- `main.py`: primary application entry point.
- `README.md`: project documentation.
- `requirements.txt`, `.gitignore`, `AGENTS.md`: configuration.

Avoid unnecessary dependencies or restructuring. Never expose secrets or commit local environments.

## 7. Git Ownership

Only the user may execute Git operations that modify repository state.

The agent may use read-only commands such as:
`git status`, `git diff`, `git log`, `git show`,
`git ls-files`, `git remote -v`, `git blame`,
`git rev-parse`, and `git branch --show-current`.

Never stage, commit, push, pull, fetch, reset, clean, restore,
switch branches, merge, rebase, stash, or otherwise mutate Git state.

Never modify `.git/`.

The agent may review changes, identify risks, and recommend Git commands. The user executes them.

Before commits, check for secrets, virtual environments, generated artifacts, unrelated changes, and unverified results.

## 8. Validation and Experiments

- Define measurable acceptance criteria where appropriate.
- Verify assumptions and identify boundary conditions.
- Prefer reproducible experiments and controlled comparisons.
- Use targeted checks before expensive full evaluations.
- Record important parameters, seeds, versions, metrics, and observations.
- Scale experiment documentation to its significance.
- Preserve evidence and report failures honestly.
- Never claim a test passed unless it actually ran.
- Distinguish observed results from expected behavior.
- Bound interactive or potentially infinite-running tests.

Do not manipulate results to support preferred conclusions.

## 9. Efficient Model and Resource Usage

AI usage, time, and computational resources are finite.

Optimize for verified technical progress per unit of resource consumption.

Adapt reasoning effort and available model capability to task difficulty:

- Simple inspection and routine work: concise, efficient reasoning.
- Reviews and bounded debugging: focused reasoning with verification.
- Difficult research, architecture, mathematics, control, and safety problems: deeper reasoning and stronger models when justified.

When model selection is available and authorized, choose appropriately. Never claim a model switch unless it occurred.

Efficiency practices:
- Read relevant files before broad searches.
- Avoid rereading unchanged material.
- Reuse verified conclusions and established context.
- Bound tool outputs and avoid unnecessary verbosity.
- Prefer targeted changes and tests.
- Avoid repeated expensive experiments.
- Investigate high-impact uncertainty early.
- Stop expanding research when evidence is sufficient.

Do not invent remaining usage estimates.

When facing known resource limits, preserve verified progress, unresolved questions, and the highest-value next action.

Never sacrifice safety, correctness, academic integrity, or essential validation to save tokens.

## 10. Continuity and Communication

- Review relevant project state before substantial tasks.
- Preserve important decisions, rationale, evidence, and limitations.
- Reconsider established decisions only when new evidence justifies it.
- Lead with findings and explain consequential reasoning.
- Ask questions only when missing information materially affects correctness.
- Keep routine responses concise; expand for complex problems.

After authorized work, report:
1. Work performed.
2. Files inspected or changed.
3. Verification executed and results.
4. Remaining risks or limitations.
5. Recommended next action.

## 11. Submission Review

When requested, check assignment compliance, reproducibility, repository structure, documentation, experiments, demonstration readiness, Git history, and AI disclosure.

Identify missing or weak evidence. Never claim full compliance without verification.

The user controls final submission.
