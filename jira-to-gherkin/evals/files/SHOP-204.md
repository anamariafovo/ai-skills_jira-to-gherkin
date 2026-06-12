# SHOP-204 — Guest checkout

**Type:** Story  
**Summary:** Allow guest users to complete checkout without creating an account

## Description

Guests should be able to buy items without signing up. The checkout flow must collect shipping and payment details and show order confirmation.

## Acceptance Criteria

### Cart to checkout

**Scenario A: Guest proceeds from cart**
- Given the cart has at least one item
- When the guest clicks "Checkout as guest"
- Then the shipping details form is displayed
- And the "Create account" upsell is shown but optional

**Scenario B: Empty cart blocks checkout**
- Given the cart is empty
- When the guest navigates to checkout
- Then they are redirected to the cart page
- And a message explains the cart is empty

### Payment

**Scenario C: Successful guest order**
- Given shipping details are complete and valid
- When the guest submits payment with a valid card
- Then the order confirmation page is displayed
- And an order confirmation email is sent

### Validation examples

| Email input | Expected result |
|-------------|-----------------|
| user@example.com | Email accepted |
| not-an-email | Inline validation error on email field |
| (empty) | Required field error on email field |

## Notes

Payment provider integration details are handled in SHOP-205.
