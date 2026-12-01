# Lab: Insufficient Workflow Validation

**Category:** Business Logic Vulnerabilities
**Difficulty:** Practitioner
**Lab link:** [Insufficient workflow validation](https://portswigger.net/web-security/logic-flaws/examples/lab-logic-flaws-insufficient-workflow-validation)

## Overview

The checkout flow assumes that reaching the order confirmation endpoint means payment has already been processed. The app never validates that the payment step was actually completed. By skipping payment and directly requesting the order confirmation endpoint with the jacket in the cart, the order is placed for free.

## Key Concepts

- **Workflow skipping:** The server trusts client navigation order — if the confirmation endpoint is reached, it assumes all prior steps (including payment) were completed.
- **Missing server-side state validation:** Each step should check that the previous step was completed successfully, not just that the current request is valid in isolation.

## Exploit Flow

### Step 1 — Study the legitimate checkout flow

Complete a cheap purchase you can afford. In Burp HTTP history, record every request in the sequence:
1. `POST /cart` — add item
2. `POST /cart/checkout` — initiate checkout / payment
3. `GET /cart/order-confirmation?order-confirmed=true` — confirmation

Note the exact format of the order confirmation request.

### Step 2 — Add the jacket to cart

Add the **Lightweight l33t leather jacket** to cart.

### Step 3 — Skip payment, go straight to confirmation

Without submitting payment, send the order confirmation request directly:
```
GET /cart/order-confirmation?order-confirmed=true HTTP/2
```

The server accepts it and places the order — lab solved.

## Remediation

- Track checkout state server-side (e.g. a session flag `payment_completed = true`) and validate it at the confirmation step.
- Never rely on the client to navigate steps in the correct order.
- Each workflow step should verify all prerequisite steps were completed before proceeding.

## Key Takeaways

- Multi-step workflows must enforce step ordering server-side, not just on the front-end.
- Always test checkout and payment flows by skipping, reordering, or replaying steps.
- The confirmation endpoint is the highest-value target — if it can be reached without payment, orders are free.
