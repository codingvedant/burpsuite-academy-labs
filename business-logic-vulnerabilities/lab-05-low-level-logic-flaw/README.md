# Lab: Low-Level Logic Flaw

**Category:** Business Logic Vulnerabilities
**Difficulty:** Practitioner
**Lab link:** [Low-level logic flaw](https://portswigger.net/web-security/logic-flaws/examples/lab-logic-flaws-low-level)

## Overview

The cart total is stored as a signed 32-bit integer. By adding enough units of the jacket (~$1337 each), the total exceeds the maximum 32-bit signed value (`2,147,483,647`) and overflows to a large negative number. Adding cheap items then nudges the total to between $0 and $100 to complete the purchase.

## Key Concepts

- **Integer overflow:** A signed 32-bit integer can hold values from −2,147,483,648 to 2,147,483,647. Exceeding the max wraps around to a large negative.
- **Arithmetic exploit:** At cent precision, the jacket ($1337.00 = 133,700 cents) overflows after ~16,062 units (16,062 × 133,700 > 2,147,483,647).
- **Fine-tuning:** After overflow, the total is a large negative. Adding cheap items brings it back toward $0 — stop when it's between $0.01 and $100.00.

## Exploit Flow

### Step 1 — Overflow the cart total with Intruder

Send `POST /cart` to Intruder:
```
productId=1&redir=PRODUCT&quantity=99
```
- Payload type: **Null payloads**, ~200 iterations
- 1 concurrent request

The total climbs rapidly, then flips to a large negative when it overflows.

### Step 2 — Nudge the total into budget

Add a cheap item (any other product) in small quantities. Each addition increases the (negative) total. Stop when the total is between **$0.01 and $100.00**.

### Step 3 — Checkout

Place the order with store credit.

## Remediation

- Use data types large enough for realistic maximum values (64-bit integers or arbitrary-precision decimal for monetary amounts).
- Enforce a server-side maximum quantity per cart item.
- Validate that the total is positive before processing checkout.
- Use a currency library that handles overflow and rounding correctly.

## Key Takeaways

- Integer overflow is a classic low-level bug that surfaces in e-commerce when quantity validation is missing.
- Always fuzz numeric inputs (quantity, price) with large values to test for overflow.
- Cart totals must be validated as positive before checkout is permitted.
