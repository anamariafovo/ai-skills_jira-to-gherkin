# Gherkin quality rules

Apply these rules to every `.feature` file produced by this skill.

## Then steps must be verifiable assertions

Split steps that join two distinct outcomes with "and" into two steps.

```gherkin
# Wrong
Then the user is redirected to the dashboard and a welcome message is displayed

# Correct
Then the user is redirected to the dashboard
And a welcome message is displayed
```

## Only one When per scenario

Subsequent actions use `And`.

```gherkin
# Wrong
When the user enters valid credentials
When the user clicks Sign In

# Correct
When the user enters valid credentials
And the user clicks Sign In
```

## And / But inherit parent keyword semantics

| Parent | And/But meaning |
|--------|-----------------|
| Given | Additional precondition |
| When | Additional action |
| Then | Additional expected result |

## No compound assertions

If a Then/And step contains "and" joining two observable outcomes, split into two steps.

## Observable language only

Steps describe what a user or tester can see — not CSS selectors, API endpoints, or class names unless the ticket explicitly requires them.

## One scenario per AC item

Each distinct acceptance criterion or numbered scenario in the ticket maps to exactly one `Scenario:` (or one row driving a `Scenario Outline`). Never combine "Scenario 1-4" into a single block.

## Feature title convention

Default: `Feature: <TICKET-KEY> - <Section or summary>`

Example: `Feature: PROJ-123 - Password reset`

## Scenario Outline usage

Use `Scenario Outline` + `Examples` when the ticket provides a table of input/output pairs for the same flow. Each row is still one logical test case; the Outline keeps DRY step text.

## Comments for traceability

Optional header comment:

```gherkin
# Source: PROJ-123 — linked from Jira description
```

Use `# FIXME:` when ticket AC is ambiguous and you made a conservative interpretation.
