# PROJ-101 — Forgot password flow

**Type:** Story  
**Summary:** User can request a password reset email

## Description

As a registered user who forgot my password, I want to request a reset link by email so that I can regain access to my account.

## Acceptance Criteria

### Happy path

1. **Valid email sends reset link** — Given the user is on the forgot password page, when they submit an email address that exists in the system, then a password reset email is sent and a confirmation message is displayed.

2. **Reset link expires after 24 hours** — Given a reset link was generated, when 24 hours have passed, then the link is no longer valid and an error message is shown if the user tries to use it.

### Security

3. **Unknown email shows generic confirmation** — Given the user is on the forgot password page, when they submit an email that is not registered, then the same confirmation message is displayed as for a valid email (no indication whether the email exists).

4. **Rate limiting after 5 attempts** — Given the user has submitted 5 reset requests within 15 minutes from the same IP, when they submit a 6th request, then the request is blocked and a rate limit message is displayed.

## Out of scope

- Social login password recovery
- Admin-initiated password reset
