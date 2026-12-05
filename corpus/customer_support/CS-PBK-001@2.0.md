# Support Tiering Playbook

| Document control | |
|---|---|
| Document code | CS-PBK-001 |
| Version | 2.0 |
| Status | Effective |
| Effective date | 2026-03-16 |
| Review due | 2027-03-16 |
| Department | Customer support |
| Document type | Playbook |
| Owner | Head of Customer Experience |
| Approver | Head of Customer Experience |
| Classification | Internal |
| Regulatory references | Reserve Bank of India (Commercial Banks – Responsible Business Conduct) Directions, 2025 (28 November 2025), para 66 (24x7 reporting of unauthorised electronic banking transactions); Reserve Bank of India (Commercial Banks – Credit Cards and Debit Cards: Issuance and Conduct) Directions, 2025 (28 November 2025), paras 67–71 (card blocking); Commercial Banks – Internal Ombudsman Directions, 2026 (14 January 2026), cl.14(1), 14(9); Commercial Banks – Managing Risks in Outsourcing Directions, 2025 (28 November 2025), para 52(3) (30-day written reply); Reserve Bank – Integrated Ombudsman Scheme (route and contact details, see LGL-POL-004) |
| Tags | support-tiers, l1, l2, l3, hand-off, vulnerable-customer, ledgerlens, service-targets |

> Kosha Financial and Nilgiri Bank are fictional. The regulations cited are real; nothing here is legal or compliance advice.

## Revision history

| Version | Date | Summary |
|---|---|---|
| 2.0 | 2026-03-16 | Re-cited to the consolidated Directions of 28 November 2025; added Internal Ombudsman auto-escalation (Directions of 14 January 2026); added vulnerable-customer, self-harm and abusive-customer rules; channel targets re-based. |
| 1.0 | 2024-06-03 | First issue: L1, L2 and L3 tiers and channel targets. |

## 1 Purpose

This playbook tells every support agent at Kosha Financial Services Private Limited ("Kosha") which tier owns which kind of contact, what each tier may and may not do, how a contact is handed on, and how quickly each channel must respond. It also fixes how an agent works with the LedgerLens assistant and how three difficult situations are handled: a vulnerable Customer, a Customer who talks of self-harm, and an abusive Customer.

## 2 Scope

It applies to all Kosha support staff in Bengaluru and Pune and to outsourced support staff working under the outsourcing agreement. Deposits, accounts and cards are those of Nilgiri Bank Limited ("the Partner Bank"); the Commercial Banks Directions bind the Partner Bank and reach Kosha through that agreement. References to "the Directions" mean the applicable Directions for our licence category.

Grievance officers (Nodal Officers, the Principal Nodal Officer and the Internal Ombudsman) are not support tiers. They form the grievance ladder in CS-GDL-002 and LGL-POL-004.

## 3 Support tiers

### 3.1 What each tier owns

| Tier | Who | Channels and queues | May do | May not do |
|---|---|---|---|---|
| L1 | Front-line agents | Chat, phone, email | Authenticate the Customer; explain status, balances and charges; register a complaint or fraud report; place a temporary card block; send macros from CS-TPL-003; raise a failed-transaction complaint with the UTR or RRN | Credit or waive money; declare a transaction fraudulent or genuine; change KYC data; lift a `frozen` or `on_hold` status; discuss why an Account is restricted |
| L2 | Specialists | Disputes, KYC, cards, fraud, deceased claims | Open and work a Dispute (`dsp_`); decide goodwill credits inside the delegation schedule; approve a card replacement; book a re-KYC appointment; own the Customer to closure | Override a regulatory clock; release a law-enforcement hold; communicate on a restriction beyond CS-GDL-007 |
| L3 | Operations and engineering | Payment Operations, Card Operations, Site Reliability Engineering | Investigate system causes, repair stuck Transactions, correct postings, supply evidence to L2 | Talk to the Customer unless L2 asks in writing |

Monetary adjustments are made only by L2 and above within the delegation schedule; L1 never promises a credit.

### 3.2 Regulatory hooks by tier

| Event | Rule | Owner |
|---|---|---|
| Report of an unauthorised electronic transaction | 24x7 reporting channels must exist (Responsible Business Conduct Directions para 66); Kosha registers every such report as a complaint with a number and timestamp at once | L1 |
| Lost, stolen or misused card | Block immediately on being informed; confirm immediately (Cards Directions paras 68–70); see CS-SOP-004 | L1, L2 cards |
| Complaint partly or fully rejected | Auto-escalated to the Internal Ombudsman (Internal Ombudsman Directions cl.14(1)) | L2, then Nodal Officer |
| Any written complaint | Written reply within 30 days of receipt | L2 and Nodal Officer |

## 4 Service targets

### 4.1 Internal targets by channel

These are Kosha's own service targets, not regulatory turnaround times (TAT).

| Channel | Hours | First response | Resolution target |
|---|---|---|---|
| In-app chat | 24x7 | Agent joins within 60 seconds in 80% of chats | L1 resolves in the session, or hands to L2 within 10 minutes |
| Phone | 24x7 for card blocking and fraud; 08:00–22:00 IST for other queries | Answered within 30 seconds in 80% of calls | Same as chat |
| Email and in-app message | Monitored 24x7 | Automatic acknowledgement with the complaint number at once; a person replies within 4 working hours | L1 within 1 working day; L2 within 5 working days of hand-off; L3 within 10 working days of request |

### 4.2 Clocks that override the targets

When a regulatory clock is shorter than an internal target, the regulatory clock governs. The clocks agents meet most often are the auto-reversal deadline of T+1 or T+5 for failed Transactions (RSK-SOP-003), the 10-working-day shadow credit for an unauthorised electronic transaction (RSK-SOP-002) and the 30-day written reply to a complaint (LGL-POL-004).

## 5 Procedure

### 5.1 Opening a contact

1. Authenticate the Customer by the app-based method before discussing an Account. Do not ask for a full Aadhaar or PAN number; the agent sees only the masked value and last four digits.
2. Identify the issue and write it as one sentence in the contact note.
3. If the Customer reports a fraud or an unauthorised transaction, stop other work, protect the Account first (card block, channel block through the L2 fraud queue) and register the complaint before anything else.
4. Give the complaint number and its timestamp before the contact ends.

### 5.2 Working with LedgerLens

LedgerLens reads Customer, payment and policy data within the agent's role and asks for confirmation before any write. Staff members shall:

1. Read the confirmation text of every write (for example a card block or a Dispute) and confirm only when it matches what the Customer asked for.
2. Treat a masked field as masked: never ask LedgerLens to reveal what the role cannot see, and never paste its output into a chat unedited.
3. Never tell a Customer about anything seen in a screening, AML or review field, even if a screen shows it. A support role should not see these fields; if one appears, report it to L2 and say nothing to the Customer (see CS-GDL-007).
4. Look up the policy section in LedgerLens search before quoting a number. A figure quoted from memory is a conduct breach.

### 5.3 Hand-offs

A hand-off is always warm: the receiving agent has the full case and the Customer does not repeat the story. The hand-off note carries:

| Field | Example |
|---|---|
| CIF number | 10 digits, as shown in LedgerLens |
| Customer's words | One sentence |
| Identifiers | UTR (IMPS, NEFT, RTGS) or RRN (UPI, card), amount in rupees, date |
| Steps already taken | "Card blocked 14:05 IST; complaint number issued" |
| Clock | The regulatory deadline, with its date |

### 5.4 Complaints at any tier

1. A Customer who expresses dissatisfaction and wants a remedy has made a complaint, in any channel; categorise it under CS-GDL-005.
2. Record the complaint number, date of receipt (day 0) and the 30-day reply date.
3. If the reply will reject the complaint wholly or partly, L2 informs the Nodal Officer before the reply goes out, so that the Internal Ombudsman review runs inside the 20-day window of CS-GDL-002.
4. Never discourage a Customer from approaching the RBI Ombudsman. Give the portal (cms.rbi.org.in) and the toll-free number 14448 on request.

## 6 Special situations

### 6.1 A vulnerable Customer

Vulnerable means the Customer's age, health, bereavement, disability or distress limits their ability to follow a normal process. A senior citizen or a person with a disability may name a representative; the agent records the representative's identity and the Customer's consent. The agent slows down, offers a call-back at the Customer's chosen time, and moves the case to an L2 owner at the first sign that the standard script is not working. RBI complaint forms recognise both "Senior Citizen" and "Person with Disabilities" as complainant categories; tag the record accordingly.

### 6.2 A Customer who talks of self-harm

1. Put the standard script aside and keep the Customer on the line.
2. Ask directly whether the Customer is safe now. If there is immediate danger, say that the national emergency number 112 should be called and stay on the line until the Customer agrees.
3. Alert the shift team lead by the team's escalation channel while the contact continues; the team lead takes over or supports.
4. After the contact, record only the facts, not a diagnosis, and refer the Customer to the helpline list in the in-app Help section.
5. Do not continue a collections, fee or complaint discussion in the same contact.

### 6.3 An abusive Customer

An agent need not accept abuse. The agent gives one calm warning, then a second, then ends the chat or call and records the exact words. The contact is never ended if the Customer is reporting a fraud in progress or a lost card: protect the Account first, then end the contact. The team lead reviews the record the same day.

## 7 Worked examples

**Example 1: two issues on one call.** On Tuesday 1 December 2026 a Customer reports a failed UPI transfer of ₹2,500 and, in the same call, an unauthorised debit of ₹9,000. Two records are opened because the clocks differ. The failed transfer is due back by T+1, which is Wednesday 2 December 2026, and ₹100 a day is owed after that. The unauthorised debit runs on the working-day rule and the 10-working-day shadow credit of RSK-SOP-002.

**Example 2: rejection on day 4.** A complaint is received on Monday 2 November 2026 (day 0). L2 decides on Friday 6 November to reject it. The rejection is partial or full, so it must be auto-escalated: the Internal Ombudsman review must start by Sunday 22 November 2026 (20 days) and the final reply must reach the Customer by Wednesday 2 December 2026 (30 days), stating that the Internal Ombudsman reviewed it and giving the RBI Ombudsman route.

**Example 3: a representative.** A 78-year-old Customer asks his daughter to speak for him about a card block. The agent confirms the Customer's consent on the call, records the daughter's name and relationship, and carries on with the block. Anything that changes the Account (a replacement card, a limit) is confirmed with the Customer himself.

**Example 4: an abusive caller reports a lost card.** After two warnings the caller is still abusive but says the card was stolen. The agent blocks the card first, confirms the block, then ends the call and records the abuse.

## 8 Records

Contact notes, hand-off notes, complaint numbers and recordings are kept for the period in the Partner Bank's records policy. Abuse and self-harm contacts are marked as sensitive notes so that only team leads and L2 can read them.

## 9 Related documents

- CS-GDL-002 Escalation Matrix: owners and time limits by issue type.
- CS-TPL-003 Response Macros Library: approved wording.
- CS-SOP-004 Card Block and Unblock SOP.
- CS-GDL-005 Complaint Categorisation Guide.
- CS-GDL-007 Frozen Account Communication Guide.
- LGL-POL-004 Grievance Redressal Policy.
- RSK-SOP-002 Disputes and Chargebacks SOP; RSK-SOP-003 Failed-Transaction TAT and Compensation SOP.

## 10 Regulatory references

See the front matter. Where a rule changes after this version's effective date, the Directions in force on the date of the Customer's transaction or complaint govern, and CS-GDL-002 and CS-FAQ-008 carry the change.
