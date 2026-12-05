# Card Block and Unblock SOP

| Document control | |
|---|---|
| Document code | CS-SOP-004 |
| Version | 2.1 |
| Status | Effective |
| Effective date | 2026-01-19 |
| Review due | 2027-01-19 |
| Department | Customer support |
| Document type | SOP |
| Owner | Head of Card Operations |
| Approver | Chief Risk Officer |
| Classification | Internal |
| Regulatory references | Reserve Bank of India (Commercial Banks – Credit Cards and Debit Cards: Issuance and Conduct) Directions, 2025 (RBI/DOR/2025-26/155, 28 November 2025), paras 67–71; Reserve Bank of India (Commercial Banks – Responsible Business Conduct) Directions, 2025 (28 November 2025), paras 66–75 (24x7 reporting; zero and limited liability; burden of proof); Reserve Bank of India (Authentication Mechanisms for Digital Payment Transactions) Directions, 2025 (25 September 2025) |
| Tags | card, block, unblock, replacement, usage-controls, 24x7, debit-card |

> Kosha Financial and Nilgiri Bank are fictional. The regulations cited are real; nothing here is legal or compliance advice.

## Revision history

| Version | Date | Summary |
|---|---|---|
| 2.1 | 2026-01-19 | Added the rule for a block request from someone other than the cardholder and the unblock checklist; wording of controls aligned with the app. |
| 2.0 | 2025-12-01 | Re-cited to the Credit Cards and Debit Cards Directions, 2025 (28 November 2025). |
| 1.0 | 2024-03-04 | First issue. |

## 1 Purpose

This SOP fixes how Kosha Financial Services Private Limited ("Kosha") blocks, unblocks, replaces and controls a debit card: the 24x7 blocking channels, what is said and sent at once, the difference between a temporary and a permanent block, the checks before an unblock, and the on and off controls for domestic, international, contactless and online use.

## 2 Scope

It covers RuPay and Visa debit cards issued by Nilgiri Bank Limited ("the Partner Bank") to Kosha Customers and handled by Kosha support (L1, L2) and the Card Operations team. Kosha does not issue credit cards. The Directions cited bind the Partner Bank and reach Kosha through the outsourcing agreement; read them as the applicable Directions for our licence category.

## 3 Definitions

| Term | Meaning |
|---|---|
| Block | A card-level stop. A block curtails card transactions but keeps the relationship; closing an Account or a card ends it. "Block" is the word for cards; an Account is frozen, not blocked |
| Temporary block | A block the Customer can lift after authentication |
| Permanent block | A block that cannot be lifted; a new card is needed |
| Usage control | A Customer setting that switches a use on or off: ATM, point of sale, online, international, contactless |
| Hold | An amount earmarked on an Account, unrelated to a card block |

## 4 Blocking channels

The Directions require a procedure and 24x7 channels for reporting the loss, theft or unauthorised use of a card or PIN (Cards Directions para 69). Kosha offers:

| Channel | Hours | Result |
|---|---|---|
| In-app card control | 24x7 | Instant temporary block; permanent block with a confirmation step |
| Phone line printed on the card and shown in the app | 24x7 | Agent blocks while the Customer is on the line |
| In-app chat | 24x7 | As phone |
| Reply to an alert SMS | 24x7 | Temporary block only |
| Email | Monitored 24x7 | Acknowledged at once, blocked by the first agent who reads it; Customers are told to use app or phone for urgent cases |

## 5 Procedure

### 5.1 Receiving a block request

1. Block immediately on being informed. Formalities (a written or in-app confirmation) may follow within a reasonable period; Kosha's period is 3 working days (Cards Directions para 68).
2. Verify the Customer lightly: registered mobile, name and last four digits of the card. This is enough to block, because a block only protects.
3. Place a temporary block in LedgerLens and confirm the write when it asks.
4. Send the Customer an immediate confirmation by SMS and in-app message (Cards Directions para 70). The macro is CS-TPL-003 M13.
5. Ask whether the card was lost, stolen or misused. If used without permission, register a complaint and begin the Dispute under RSK-SOP-002.

### 5.2 Temporary or permanent

| Reason | Block type |
|---|---|
| Customer misplaced the card and may find it | Temporary |
| Card lost or stolen and not found; card seen by a third party; card data leaked | Permanent |
| Customer unsure | Temporary, review within 24 hours |
| Kosha detects suspicious use | Temporary until L2 reviews |

A permanent block is never reversed. The Customer asks for a replacement.

### 5.3 A block by Kosha

Kosha may block, deactivate or suspend a card only under this SOP. The Customer is told at once, electronically, with the reason (Cards Directions para 67). The reasons given are card-security reasons only: "suspicious use of the card", "card data may be compromised", "the card is expired". If the block comes from any other function of the bank, L1 does not give a reason and follows CS-GDL-007; the block macro is not used.

### 5.4 Unblocking

Only a temporary block is lifted. Before lifting:

1. Authenticate the Customer strongly: in-app authentication plus a one-time password to the registered mobile.
2. Confirm the block was temporary and has no L2 review or fraud marker on it.
3. Ask whether the card or PIN may have been seen by anyone else. If yes, the block becomes permanent.
4. Lift in LedgerLens, confirm the write, and send CS-TPL-003 M14.
5. Tell the Customer that no new card was issued.

### 5.5 Replacement

A replacement for a blocked card is issued only with the Customer's explicit consent (Cards Directions para 71). The Customer's consent is recorded in the case note. Delivery target is 7 working days; the old card stays blocked after the new one is active.

### 5.6 Usage controls and limits

New cards are issued with ATM and point-of-sale use on in India. Online, international and contactless use are switched on by the Customer in the app. The Customer can reduce a limit at any time; an agent may reduce a limit by phone after authentication. Only the Customer can increase it in the app, within the product ceiling the app displays. An agent never quotes a ceiling from memory. A card block does not stop UPI, which runs on its own authentication.

## 6 Exceptions and edge cases

1. A Customer who blocked by mistake: lift the temporary block (5.4). If it was permanent, the replacement route applies; do not reuse the old card.
2. A request from someone other than the cardholder (spouse, parent, friend): block temporarily, because a block protects. Give no information about the Account, and do not confirm the person is a Customer. Tell the caller that the cardholder has been notified. Only the cardholder can unblock.
3. A Customer with a joint Account: each holder's card is separate; block only the card the caller names unless the caller asks for both.
4. A card blocked as a precaution but later found with a transaction before the report: see section 7, example 1.
5. A card in transit and not yet activated: a permanent block cancels delivery.
6. A Customer who asks to disable international use before travel: use the control, not a block.

## 7 Worked examples

**Example 1: lost card at 23:50.** On Friday 4 December 2026 a Customer reports at 23:50 that a card was stolen. The agent blocks immediately and confirms. A debit of ₹6,500 at 23:49 has already happened. It is a Transaction before the report. If the Customer did not share any credentials and reports within 3 working days of the alert, zero liability applies (RSK-SOP-002). Any attempt after 23:50 is the bank's loss.

**Example 2: a block by mistake.** A Customer taps temporary block in the app at 10:00 on Monday 2 November 2026 and calls at 10:15. The agent authenticates the Customer, confirms the block was temporary and lifts it. No new card is issued.

**Example 3: a spouse reports the loss.** At 14:00 a caller says he is a Customer's husband and that her debit card was stolen. L1 blocks the card temporarily, gives no Account details, sends the cardholder the block message, and tells the caller only that the card has been blocked. The cardholder unblocks it later through the app.

**Example 4: a permanent block and replacement.** A card is blocked permanently on Tuesday 3 November 2026. A replacement is issued only if the Customer says yes. With consent recorded on 3 November, the delivery target is 7 working days.

## 8 Records

Every block and unblock is stored in LedgerLens with date, time, channel, agent and the Customer's words. Records are kept under the Partner Bank's records policy.

## 9 Related documents

CS-PBK-001 Support Tiering Playbook; CS-TPL-003 Response Macros Library (M13, M14); CS-GDL-007 Frozen Account Communication Guide; RSK-SOP-002 Disputes and Chargebacks SOP; RSK-RBK-005 Account Takeover Response Runbook.

## 10 Regulatory references

See the front matter. Liability after a report: the bank bears losses after the Customer has reported, subject to the rules of RSK-SOP-002.
