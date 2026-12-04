# Phase II: Autonomous Systems

## Objective and status

Build an evidence-based foundation for a future 2D autonomous-driving system, then implement and evaluate it in bounded milestones. **Current status: Milestone 0 (workspace setup).** This workspace contains no V2 architecture or implementation yet.

The completed [V1 simulator](../README.md) remains the reference prototype in [`main.py`](../main.py) and the existing research and engineering directories. V2 work belongs under `phase-2/`; it must not silently change V1 behavior or present V1 measurements as V2 results.

## Workflow

Start each milestone with a defined question and evidence from primary sources or controlled experiments. Record assumptions and limitations, compare options, document consequential choices in an Architecture Decision Record (ADR), implement only after the choice is justified, and validate against measurable criteria. Keep simulator ground truth separate from future perception estimates in interfaces, logs, and reported metrics; do not use ground truth as an implicit controller input.

The roadmap is a planning outline, not a set of assignment acceptance criteria. Refine each milestone's scope with the project owner before implementation.

| Milestone | Planning focus |
|---|---|
| M0 | Workspace and documentation conventions (current) |
| M1 | Research questions, evidence, and requirements |
| M2 | Architecture options and documented decisions |
| M3 | Minimal V2 simulation foundation |
| M4 | Perception and state estimation experiments |
| M5 | Planning, control, and safety integration |
| M6 | Reproducible evaluation and failure analysis |
| M7 | Documentation and submission review |

## Workspace map

| Location | Purpose |
|---|---|
| [`research/`](research/) | Sources, research questions, and evidence notes |
| [`engineering/`](engineering/) | Engineering notes and [development log](engineering/development-log.md) |
| [`decisions/`](decisions/) | [ADR convention](decisions/README.md) and future decisions |
| [`experiments/`](experiments/) | Configurations, run records, metrics, and analysis |
| [`tests/`](tests/) | V2 checks once behavior exists |
| [`src/self_driving_v2/`](src/self_driving_v2/) | Future V2 Python package; currently empty |
| [`assets/`](assets/) | Phase II figures and other referenced assets |

## Development conventions

- Use descriptive lowercase `snake_case` for Python modules, functions, and test files; name tests `test_*.py`. Keep V2 code under `src/self_driving_v2/` and tests under `tests/`.
- Add tests for observable behavior and boundary conditions when implementing V2 features. Run focused checks first and record the exact command and result.
- For each experiment, record the question, configuration and seed (if applicable), code revision, environment and dependency versions, metric definitions, raw observations, and limitations. Label expected behavior separately from measured results.
- Use the existing pinned requirements until a demonstrated need justifies a change. Do not add a framework by default.
- Before submission, review AI-assisted material against the assignment's authorship and disclosure rules.
