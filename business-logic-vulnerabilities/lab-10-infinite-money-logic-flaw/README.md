# Lab: Infinite Money Logic Flaw

**Category:** Business Logic Vulnerabilities
**Difficulty:** Practitioner
**Lab link:** [Infinite money logic flaw](https://portswigger.net/web-security/logic-flaws/examples/lab-logic-flaws-infinite-money)

## Overview

The shop sells $10 gift cards. The `SIGNUP30` discount code gives 30% off, reducing a gift card to $7. Redeeming the gift card adds $10 back to your store credit — a net gain of $3 per cycle. Repeating ~450 times generates enough credit to buy the $1337 jacket.

## Key Concepts

- **Circular business logic:** Discount applied to a redeemable instrument creates a profitable loop — the system never checks whether the discount makes the transaction net-positive for the attacker.
- **Burp macro automation:** Manual repetition is impractical; a Burp session handling macro automates the full gift card cycle (add → discount → checkout → redeem).

## Exploit Flow

### Step 1 — Obtain SIGNUP30 discount code
Sign up to the newsletter via the link at the bottom of the homepage.

### Step 2 — Verify the loop manually
1. Add gift card to cart → apply `SIGNUP30` → checkout ($7 spent)
2. Note the gift card code on the confirmation page
3. Redeem at `/my-account` → balance increases by $10 → net +$3

### Step 3 — Build a Burp macro (Settings → Sessions → Macros)

Record these 5 requests in order:
1. `POST /cart` — add gift card (productId for gift card, qty 1)
2. `POST /cart/coupon` — apply `SIGNUP30`
3. `POST /cart/checkout` — place order
4. `GET /cart/order-confirmation?order-confirmed=true` — get gift card code
5. `POST /gift-card` — redeem it

**Configure step 4:**
- Under "Custom parameter locations in response" → **Add**
- Highlight the gift card code in the response HTML
- Name it `gift_card_code`

**Configure step 5:**
- Set `gift-card` parameter → **Derive from prior response** → `gift_card_code`
- Set `csrf` → **Use preset value** (auto-filled)

### Step 4 — Set up session handling rule

Settings → Sessions → Session handling rules → Add:
- Action: **Run a macro** → select your macro
- **Scope tab → Tools scope:** check **Intruder only**
- **URL scope:** add the lab URL with subdomains

### Step 5 — Run Intruder

1. Send any request (e.g. `GET /`) to Intruder
2. Positions tab → **Clear §** (no payload markers)
3. Payloads tab → **Null payloads** → Generate: **450**
4. Resource pool → **1 concurrent request**
5. Start attack — balance increases $3 per iteration

### Step 6 — Buy the jacket

Once balance exceeds $1337, purchase the **Lightweight l33t leather jacket**.

## Remediation

- Prevent gift cards (or any redeemable instrument) from being purchased with discounts that make them net-profitable.
- Track discount codes per order type — don't allow promotional codes on gift cards.
- Apply a minimum net-spend check: if redeeming the item yields more than its purchase cost, block the discount.

## Key Takeaways

- Business logic flaws often arise from combining two individually valid features (discount + gift card) in ways the developer didn't anticipate.
- Always test whether discounts can be applied to redeemable instruments.
- Burp macros with grep extraction are essential for automating multi-step exploit loops.
