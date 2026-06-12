# NDC AI — Agent Skills

Cursor Agent Skills for the NDC AI workshop. Each skill is a self-contained folder with a `SKILL.md` file that teaches the agent how to perform a specific task.

## Skills

| Skill | Description |
|-------|-------------|
| [jira-to-gherkin](./jira-to-gherkin/) | Fetch Jira ticket acceptance criteria and generate Gherkin `.feature` test cases |

## Installation

Copy or symlink a skill into one of Cursor's skill directories:

```bash
# User-level (available in all projects)
cp -r jira-to-gherkin ~/.cursor/skills/

# Or project-level (available only in that repo)
mkdir -p /path/to/your-project/.cursor/skills
cp -r jira-to-gherkin /path/to/your-project/.cursor/skills/
```

Cursor discovers skills automatically from `SKILL.md` frontmatter. The agent invokes a skill when the user's prompt matches its `description`.

## jira-to-gherkin

Turn Jira tickets, user stories, or bug reports into well-structured Gherkin `.feature` files for BDD testing.

### When it triggers

- You share a Jira ticket key (`PROJ-123`) or URL
- You ask for Gherkin, BDD scenarios, or test cases from a ticket
- You paste acceptance criteria and want `.feature` output

### Requirements

- **Live Jira fetch:** Atlassian MCP (`plugin-atlassian-atlassian`) with access to your Jira site
- **Offline mode:** Works with pasted ticket text or local markdown files — no MCP needed
- **Validation:** Python 3 (for the bundled validator script)

### Example prompts

```
Generate Gherkin test cases from PROJ-123 and write them to tests/features/
```

```
Convert the guest checkout story in jira-to-gherkin/evals/files/SHOP-204.md
into Gherkin scenarios. Include a Scenario Outline for the email validation table.
```

```
Write BDD test cases from BUG-88 — one scenario per AC item.
Save to tests/features/BUG-88__mobile_login.feature
```

### Workflow

1. **Resolve ticket content** — fetch from Jira via MCP, read a local file, or use pasted text
2. **Enumerate scenarios** — map each acceptance criterion to exactly one `Scenario:` block
3. **Write Gherkin** — follow rules in `references/gherkin-quality.md`
4. **Validate** — run the bundled validator on every generated file
5. **Summarize** — report ticket source, scenario count, file paths, and validation status

### Options

| Flag | Effect |
|------|--------|
| `--output-dir <path>` | Output directory (default: `tests/features/`) |
| `--ticket-key <KEY>` | Override ticket key for traceability prefixes |
| `--single-file` | Combine all sections into one `.feature` file |
| `--dry-run` | Enumerate scenarios and plan file paths without writing |
| `--no-prefix` | Omit ticket key from scenario titles |

### Validate generated features

```bash
python jira-to-gherkin/scripts/validate_feature.py tests/features/*.feature
```

The validator checks Gherkin structure, enforces one `When` per scenario, and flags compound assertions in `Then` steps.

### Directory layout

```
jira-to-gherkin/
├── SKILL.md                      # Agent instructions (entry point)
├── references/
│   └── gherkin-quality.md        # BDD writing rules
├── scripts/
│   └── validate_feature.py       # Post-generation validator
└── evals/
    ├── evals.json                # Skill evaluation test cases
    └── files/                    # Sample ticket markdown for offline evals
        ├── PROJ-101.md
        ├── SHOP-204.md
        └── BUG-88.md
```

### Evals

The `evals/` folder contains sample tickets and expected outcomes for measuring skill quality. Run evals with the [skill-creator](https://github.com/anthropics/skills) tooling or manually by prompting the agent with the eval prompts in `evals/evals.json`.

## Adding a new skill

1. Create a folder with a `SKILL.md` file
2. Add YAML frontmatter with `name` and `description` (the description controls when the agent invokes the skill)
3. Write clear step-by-step instructions in the body
4. Add supporting files (`references/`, `scripts/`, `evals/`) as needed
5. Update the table in this README

See the [Cursor skills documentation](https://docs.cursor.com/context/skills) for the full skill format.
