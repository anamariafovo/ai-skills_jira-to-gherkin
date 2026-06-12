---
name: jira-to-gherkin
description: Fetch Jira ticket instructions and acceptance criteria, then generate Gherkin (.feature) test cases. Use this skill whenever the user mentions Jira tickets, acceptance criteria, BDD scenarios, Gherkin, .feature files, or test cases from a ticket — even if they only paste a ticket key like PROJ-123, share a Jira URL, or say "write tests for this story". Also use when converting user stories, bug reports, or Confluence-linked specs into executable Gherkin scenarios.
compatibility: Requires Atlassian MCP (plugin-atlassian-atlassian) for live ticket fetch. Works offline when the user provides ticket text or a local markdown file.
---

# Jira ticket → Gherkin test cases

Turn Jira ticket instructions into well-structured Gherkin `.feature` files. The skill fetches the ticket (or reads provided content), extracts testable requirements, and writes scenarios that follow BDD quality rules.

## When to use

- User gives a Jira ticket key (`PROJ-123`), URL, or Confluence link with acceptance criteria
- User asks to "write Gherkin", "create BDD scenarios", or "generate test cases from this ticket"
- User pastes ticket description / AC and wants `.feature` output
- User wants to trace scenarios back to a ticket for QA or TestRail import

## Inputs (resolve in this order)

1. **Explicit ticket reference** — key (`SPOTT-4821`), full Jira URL, or Confluence URL in the prompt
2. **Local ticket file** — path like `tickets/PROJ-123.md` if the user or repo already cached the ticket
3. **Pasted content** — description / AC block in the chat when no ticket ID is given

If none of the above is available, ask for a ticket key, URL, or pasted requirements before generating.

## Workflow

### Step 1 — Resolve ticket content

#### Live fetch (preferred when Atlassian MCP is available)

1. Call `getAccessibleAtlassianResources` if you need a `cloudId`. If the user gave a site URL (e.g. `https://myteam.atlassian.net/browse/PROJ-123`), try the hostname as `cloudId` first.
2. Fetch the issue with `getJiraIssue`:
   - `issueIdOrKey`: ticket key from prompt or URL
   - `responseContentFormat`: `"markdown"` for readable description and comments
3. Collect these fields from the response:
   - Summary (scenario context / Feature naming)
   - Description (requirements narrative)
   - Acceptance Criteria — look in description headings (`Acceptance Criteria`, `AC`, `Test Scenarios`), custom fields, or checklist items
   - Issue type, labels, components (optional metadata for Feature title)
   - Linked Confluence pages or remote links — fetch with `getConfluencePage` (`contentFormat`: `"markdown"`) when AC lives on a linked page
4. If fetch fails (auth, permissions, wrong key), say so clearly and offer to continue from pasted text or a local file.

#### Offline / fallback

- Read a local markdown file if the user points to one
- Use pasted ticket text from the conversation
- Never invent requirements that aren't in the ticket

Print a short source summary before generating:

```
[TICKET SOURCE]
  Key        : PROJ-123
  Summary    : User can reset password via email
  AC sections: 2 found (Happy path, Error handling)
  Extra pages: none
```

### Step 2 — Extract testable scenarios

Parse the ticket into discrete scenarios before writing any Gherkin.

**What counts as one scenario:**
- Numbered AC items (`Scenario 1:`, `1.`, `AC1`)
- Bulleted user journeys under a section heading
- Given/When/Then blocks already in the ticket (preserve intent, normalize wording)
- BDD-style examples in tables (one scenario per row when each row is a distinct case)

**Grouping:**
- Use ticket section headings for `Feature:` titles (e.g. `Feature: PROJ-123 - Password reset`)
- When the ticket has multiple logical sections, create one `.feature` file per section OR one file with multiple `Feature:` blocks only if the user's project convention expects a single file — default to **one file per section** named from the section slug

**Traceability:**
- Prefix each `Scenario:` title with the ticket key when helpful: `Scenario: PROJ-123 - Valid email sends reset link`
- Add a comment line after `Feature:` when useful: `# Source: PROJ-123`

**Pre-write gate:** Enumerate every scenario and confirm the count. If the ticket lists N distinct AC scenarios, you must produce exactly N `Scenario:` blocks. Print:

```
[SCENARIO ENUMERATION]
  1. Valid email sends reset link
  2. Unknown email shows generic confirmation
  ...
  Total: 5 scenarios → 5 Scenario blocks planned
```

Do not write files until enumeration is complete.

### Step 3 — Write Gherkin

Read `references/gherkin-quality.md` and apply every rule to each scenario.

**File layout (default):**

```
<output-dir>/
  <ticket-key>__<section-slug>.feature
```

Default `output-dir`: `tests/features/` relative to the workspace, or the path the user specifies.

**Minimal template:**

```gherkin
# Source: PROJ-123 — User can reset password via email
Feature: PROJ-123 - Password reset

  Scenario: PROJ-123 - Valid email sends reset link
    Given the user is on the forgot password page
    When the user submits a registered email address
    Then a password reset email is sent
    And a confirmation message is displayed

  Scenario: PROJ-123 - Unknown email shows generic confirmation
    Given the user is on the forgot password page
    When the user submits an unregistered email address
    Then the same confirmation message is displayed
    And no password reset email is sent
```

**Step writing guidelines:**
- `Given` = preconditions and starting state
- `When` = the user action or trigger (only one `When` per scenario; further actions use `And`)
- `Then` / `And` after `Then` = observable, verifiable outcomes
- Prefer user-facing language over implementation details (`the login form is displayed` not `the LoginForm component renders`)
- Split compound outcomes — never join two assertions with "and" in one step

**Edge cases from the ticket:**
- Explicit error paths → separate scenarios or clearly named scenarios (not buried in comments)
- Boundary values mentioned in AC → include as Examples in a `Scenario Outline` when the ticket provides a table of inputs/outputs
- Out-of-scope items → note in a `# Out of scope:` comment, do not generate scenarios for them

### Step 4 — Validate output

Run the bundled validator on every file written:

```bash
python scripts/validate_feature.py <path-to.feature>
```

Fix any reported errors before finishing. The validator checks:
- Valid Gherkin structure (`Feature`, `Scenario`, step keywords)
- No multiple `When` steps in one scenario
- No compound "and" assertions in `Then`/`And` steps (heuristic)
- Scenario count matches the pre-write enumeration when a count was printed

If Python is unavailable, manually apply the same checks from `references/gherkin-quality.md`.

### Step 5 — Summarize

Always print:

```
─────────────────────────────────────────
Gherkin Generation Summary
─────────────────────────────────────────
Ticket      : PROJ-123
Source      : Jira (live) | local file | pasted text
Scenarios   : 5 enumerated → 5 written
Files       :
  - tests/features/PROJ-123__password_reset.feature
Validation  : passed (validate_feature.py)
Notes       : AC item 3 was ambiguous — scenario uses conservative interpretation
─────────────────────────────────────────
```

## Flags and options

| Option | Effect |
|--------|--------|
| `--output-dir <path>` | Write `.feature` files here (default: `tests/features/`) |
| `--ticket-key <KEY>` | Override ticket key for traceability prefixes |
| `--single-file` | Put all sections in one `.feature` file (multiple `Feature:` blocks) |
| `--dry-run` | Print enumeration and planned file paths only; do not write files |
| `--no-prefix` | Omit ticket key from `Scenario:` titles |

## What not to do

- Do not publish to TestRail or run Playwright — generation only
- Do not invent acceptance criteria not present in the ticket
- Do not merge multiple AC scenarios into one `Scenario:` block
- Do not skip the pre-write enumeration gate
- Do not use `trcli` or external importers unless the user explicitly asks

## Bundled resources

| Path | When to read |
|------|----------------|
| `references/gherkin-quality.md` | Before writing any `.feature` file |
| `scripts/validate_feature.py` | After writing each `.feature` file |
