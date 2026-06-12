# BUG-88 — Login button disabled on mobile

**Type:** Bug  
**Summary:** Sign In button stays disabled on iOS Safari after autofill

## Description

On iOS Safari, when the user uses password autofill for email and password fields, the Sign In button remains disabled even though both fields appear filled.

## Steps to reproduce

1. Open sign-in page on iOS Safari
2. Tap email field and select saved credentials via autofill
3. Observe Sign In button state

## Expected behavior

- Sign In button becomes enabled when both email and password fields contain values
- Tapping Sign In submits the form and navigates to the home page on success

## Actual behavior

- Sign In button stays disabled after autofill
- User must manually re-type one character to enable the button

## Acceptance Criteria (fix verification)

1. After autofill completes, the Sign In button is enabled without manual re-entry
2. Manual entry still enables the button as before
3. Submitting with valid credentials redirects to the home page
4. Submitting with invalid credentials shows an inline error and keeps the user on the sign-in page
