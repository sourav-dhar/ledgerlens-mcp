# Mule Account Detection Playbook

| Document control | |
|---|---|
| Document code | RSK-PBK-004 |
| Version | 1.2 |
| Status | Effective |
| Effective date | 2026-11-30 |
| Review due | 2027-11-30 |
| Department | Risk |
| Document type | Playbook |
| Owner | Head of Fraud Analytics |
| Approver | Chief Risk Officer |
| Classification | Confidential |
| Regulatory references | Reserve Bank of India (Commercial Banks – Know Your Customer) Directions, 2025 (RBI/DOR/2025-26/169, 28 November 2025), as amended by the Second Amendment Directions, 2026 (RBI/2026-27/311, DoR.AML.REC.No.263/14-01-001/2026-27, 27 November 2026), para 68 (SOP for bank-initiated debit hold on money mule accounts) and para 50(1A) (hold records); Prevention of Money-laundering Act, 2002 (suspicious transaction reporting through the Partner Bank's Principal Officer); SOP for NCRP-CFCFRMS, Custody, Restoration of money and Grievance Redressal (Ministry of Home Affairs, I4C, 2 January 2026), para 10.1(a) |
| Tags | mule-account, debit-hold, typology, ncrp, edd, structuring, fraud |

## Revision history

| Version | Date | Summary |
|---|---|---|
| 1.2 | 2026-11-30 | Added the bank-initiated debit-hold steps for the RBI Second Amendment Directions of 27 November 2026; recorded Kosha's decision on early adoption. |
| 1.1 | 2025-09-15 | Retuned the mule_account rule thresholds; added device-sharing signal. |
| 1.0 | 2025-02-10 | First issue: signals, rule and escalation to Financial Crime Operations. |

> Kosha Financial and Nilgiri Bank are fictional. The regulations cited are real; nothing here is legal or compliance advice.

## 1 Purpose and triggers

This playbook tells Fraud Analytics, Fraud Operations and L2 specialists how to spot a money mule account, what to do with it, and how to place, explain and lift a bank-initiated debit hold. It is triggered by any of these:

- a `mule_account` AML alert (CMP-SOP-002);
- an NCRP or 1930 complaint that names a Kosha account number or VPA;
- a request from the Partner Bank or a law-enforcement agency;
- a staff member's Transaction review request under RSK-RBK-005 or RSK-SOP-002.

## 2 Scope

It covers Customers of Kosha on `savings_regular`, `savings_salary`, `current` and BSBD accounts. A police, court or CFCFRMS direction is handled by LGL-SOP-005, which prevails where it differs. A hold is not a freeze, a lien or a card block; support wording is in CS-GDL-007.

## 3 Definitions

| Term | Meaning |
|---|---|
| Money Mule Account | An account used on behalf of another person, knowingly or unknowingly, to receive, layer or transfer the proceeds of a scheduled offence, financial fraud or terrorist financing |
| Highly Suspicious account or transaction | One for which the bank's own assessment is that a debit hold is warranted; not every suspicious transaction qualifies |
| Debit hold | A restriction that stops money leaving, for a stated transaction amount or for the account (a Hold in the glossary sense; see `on_hold` for transactions) |
| Reference to police | The written report of the hold and its reasons to the jurisdictional police authority |

## 4 Roles and responsibilities

| Role | Responsibility |
|---|---|
| L1 support | Never discuss a hold decision; pass the Customer's explanation to Fraud Operations |
| L2 fraud specialist | Reviews alerts, collects facts, recommends a hold |
| Head of Fraud Analytics | Owns the signals and rule thresholds |
| Head of Fraud Operations | Approves a hold at the higher level required; signs the notice and the decision |
| Nodal Officers | Receive and resolve hold complaints within 30 calendar days |
| Principal Officer (the Partner Bank's officer on record with FIU-IND) | Receives STR escalations from Kosha's Financial Crime Operations and files every report (CMP-SOP-003) |

## 5 Signals

| Signal | Kosha threshold (fictional) | Points |
|---|---|---|
| S1 New account | Opened less than 90 days ago | 1 |
| S2 Rapid in-and-out | At least 80% of credited value debited within 2 hours | 1 |
| S3 Many unrelated payers | 15 or more distinct payers in 24 hours with no earlier relationship | 1 |
| S4 Device sharing | The same device ID used on 3 or more Customers | 2 |
| S5 NCRP reference | The account number or VPA is named in an NCRP or 1930 complaint | 3 |

The `mule_account` typology rule adds the points. Score 1 or 2 is `low`, 3 is `medium`, 4 or 5 is `high`, and 6 or more, or S5 with any other signal, is `critical`. A score alone never justifies a hold.

## 6 Pre-hold steps

1. **Triage (L2, same working day for `high` and `critical`).** Open the alert, look at the Account's age, the KYC profile and the Transaction history for 30 days.
2. **Contextualise.** Check whether the pattern has an innocent source: a society or college collection, a group trip, a marketplace seller. Ask the Customer only through normal service contact; do not reveal an STR.
3. **Enhanced due diligence** under CMP-SOP-004 for `medium` and above.
4. **STR decision** under CMP-SOP-003; a filed STR does not by itself restrict the Account.
5. **Recommend** a hold only if there is a high degree of suspicion linked to a scheduled offence, financial fraud or terrorist financing. Prefer a hold on the suspect Transaction amount over the whole account. No mechanical, account-level holds from a score.

## 7 The bank-initiated debit hold

### 7.1 When it is available

The Second Amendment Directions of 27 November 2026 commence on **1 July 2027**, or earlier if the bank adopts the SOP. Kosha and the Partner Bank have decided to adopt early, from **1 February 2027**, recorded by the Risk Management Committee on 30 November 2026. Until 1 February 2027 sections 7.2 to 7.6 are not used; sections 5 and 6 apply and a hold arises only from a direction under LGL-SOP-005. A hold placed earlier that is not covered by a police or court direction is reviewed and aligned to this section.

### 7.2 Approval and placement

The L2 specialist records the facts, the scheduled offence suspected, and why a lesser step is not enough. The Head of Fraud Operations approves at the higher level. The system places the hold for the stated amount or the account.

### 7.3 Notice to the Customer

Send the notice promptly where the Customer has a mobile number or email on record, by app message, SMS or email. If neither is on record, send it by the end of the next working day (Saturdays count, except the second and fourth, as in CORP-GDL-006). The notice gives the reasons for the hold, how it is removed, the contact of the Nodal Officer, and a request for the Customer's explanation within **7 calendar days**. It does not mention any STR.

### 7.4 Explanation and decision

The Directions ask for the explanation within 7 calendar days. Kosha counts these 7 days from the date the notice is sent, never earlier than the hold date, so the Customer always has the full period.

1. Decide **within 7 calendar days of receiving the explanation**: remove the hold, or continue it and report to the jurisdictional police authority with reasons.
2. If no explanation arrives within the 7 days, continue the hold and report to police, then run EDD.

### 7.5 After the police reference

1. Comply with any lawful police or court direction and tell the Customer: promptly if digital, otherwise by the end of the next working day.
2. If the police give no direction requiring continuation within **30 calendar days of the reference**, remove the hold on **day 31** if EDD is satisfactory. If it is not, continue the hold and apply the inoperative-account instructions.
3. A hold that is also an NCRP hold stays under the NCRP or police direction. The bank submits within **7 calendar days** of a Customer's complaint about such a hold; see LGL-SOP-005.

### 7.6 Records

Keep dates, reasons and correspondence for **5 years**. Keep MIS of holds by outcome. Designated Nodal Officers resolve each complaint within **30 calendar days**.

## 8 Timeline

| Step | Clock | Starts |
|---|---|---|
| Notice to Customer | Promptly if digital; end of next working day otherwise | Hold placed |
| Customer explanation | 7 calendar days | Notice sent (Kosha reading) |
| Decision | 7 calendar days | Explanation received |
| Release if no police direction | Day 31 | Reference to police |
| Complaint resolution | 30 calendar days | Complaint received |
| Hold records | 5 years | Hold ends |

## 9 Worked examples and edge cases

**9.1 A hold placed Friday 17:30.** On Friday 5 February 2027 at 17:30 a hold goes on, and the Customer has no mobile number or email on record. Saturday 6 February is a first Saturday, so it is a working day and the notice is due by the end of Saturday 6 February 2027. A Customer with an app on record is told that evening. Kosha counts the 7 days from the notice date: explanation by 13 February 2027. Had the hold gone on Friday 12 February 2027, Saturday 13 February is a second Saturday and not a working day, so the notice would be due by the end of Monday 15 February.

**9.2 A student account with 40 small credits in an hour.** A `student` Customer's account, open for 2 years, receives 40 UPI credits of ₹50 to ₹300 (total ₹7,800) from 40 payers in one hour and pays nothing out. Only S3 fires: score 1, `low`. No hold. L1 checks the payer narrations; a college fest collection is the likely explanation. If instead the account were 5 weeks old and 90% of the money left within 20 minutes, S1, S2 and S3 would fire: score 3, `medium`, L2 review and EDD, but still no hold without a link to a scheduled offence.

**9.3 Explanation sent late in the window.** Hold on day 0; the Customer sends documents on day 6. The decision is due within 7 days of receipt, by day 13, not day 7.

**9.4 No police direction.** Hold on day 0; reference to police on day 10; no direction. The 30 calendar days run to day 40 from the hold; the hold is removed on day 31 after the reference, day 41 from the hold, if EDD is satisfactory. If EDD is not satisfied, it continues and inoperative-account instructions apply.

**9.5 A salaried Customer paid by a stranger.** A `salaried` Customer received ₹2,00,000 by UPI from an unknown person after selling a second-hand car. A hold is placed on ₹2,00,000 only, not on the salary. The Customer sends the sale deed on day 3; the hold is removed by day 10 at the latest.

**9.6 Hold on a nodal, pool or escrow account.** Whether the final Directions exempt these accounts is not confirmed here. Do not place a hold on one; refer to the Head of Fraud Operations and the Chief Compliance Officer.

## 10 Related documents

- CMP-SOP-002 Transaction Monitoring and Alert Handling SOP
- CMP-SOP-003 STR and CTR Filing to FIU-IND SOP
- CMP-SOP-004 Customer Due Diligence and Enhanced Due Diligence SOP
- LGL-SOP-005 Law-Enforcement Request and Account Freeze SOP
- CS-GDL-007 Frozen Account Communication Guide
- RSK-RBK-005 Account Takeover Response Runbook
- RSK-POL-001 Fraud Risk Management Policy
