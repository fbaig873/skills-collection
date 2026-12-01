# Curriculum format

The checker script and tutor mode rely on these names, headings and fields.

```
docs/learn/
├── 00-plan.md        overview
├── 01-<stage>.md     one file per stage
├── 02-<stage>.md
├── answers.md        kept apart so answers aren't seen early
└── progress.md       the learner's state
```

Link to project files with relative Markdown links, such as `[reorder](../../src/layout.py)`.

## 00-plan.md

```markdown
# Rebuilding <project>: learning plan

Written against commit <hash or "no git">.

## Learner
What they know, hours per week, goal. Mark assumptions as assumptions.

## The finished project
What it does, and one diagram of its parts.

## Rules for your rebuild
Separate folder and anything that must differ from the original.

## Stages
| # | Stage | You end up with | Objectives | Hours |

## How to work through an objective
Predict, study, close the original, build, check "Done when", compare, answer.

## Not covered
- `path/or/glob/**`: reason
```

Every pattern under "Not covered" goes in backticks so the checker can read it.

## Stage file

```markdown
# Stage 2: <name>

**Result:** what runs at the end of this stage.

### Objective 2.1: <what the learner will be able to do>

**Needs:** 1.1, 1.3
**Time:** 60 min
**New concepts:** nullable types, unit tests

Explain each new concept in a few plain sentences, with a link to official docs where useful.

**Study:** [Categories](../../src/categories.py)

**Build:** steps, rules, signatures or tests. No full solution.

**Done when:** an observable result.

**Check yourself:** one to four questions, mostly "why" and "what breaks if".
```

- IDs are `<stage>.<number>`.
- **Needs** lists earlier IDs, or `none`.
- Every project file appears as a link inside at least one objective, or under "Not covered". A link in **Study** means the learner should read it for that objective.
- A warm-up with nothing to study writes `**Study:** none`.

## answers.md

Headed by objective ID. Short answers, with hints before solutions where a question is a puzzle.

## progress.md

```markdown
# Progress

Current objective: 1.1
Rebuild folder: <path>

| ID | Status | Date | Notes |
|----|--------|------|-------|
| 1.1 | not started | | |

## Shaky concepts
Things to revisit, with the objective where they appeared.

## Learner preferences
What helps this person, learned during sessions.
```

Statuses: `not started`, `in progress`, `done`, `skipped`.
