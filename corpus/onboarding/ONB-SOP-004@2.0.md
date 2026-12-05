# Periodic Re-KYC SOP

| Document control | |
|---|---|
| Document code | ONB-SOP-004 |
| Version | 2.0 |
| Status | Effective |
| Effective date | 2025-12-20 |
| Review due | 2026-12-20 |
| Department | Onboarding |
| Document type | SOP |
| Owner | Head of KYC Operations |
| Approver | Chief Compliance Officer |
| Classification | Internal |
| Regulatory references | Reserve Bank of India (Commercial Banks – Know Your Customer) Directions, 2025 (RBI/DOR/2025-26/169, 28 November 2025), para 42 (periodic updation); Reserve Bank of India (Commercial Banks – Know Your Customer) Directions, 2025, para 42(2) (low-risk customers: one year from the due date or 30 June 2026, whichever is later); Reserve Bank of India, KYC (Amendment) Directions, 2025 (RBI/2025-26/51, 12 June 2025); Reserve Bank of India (Commercial Banks – Know Your Customer) Directions, 2025, para 43 (PAN or Form 60 for existing customers) and para 18 (no rejection without application of mind); Prevention of Money-laundering (Maintenance of Records) Rules, 2005, r.9(9B) and r.10(3) |
| Tags | re-kyc, periodic-updation, risk-category, low-risk-relaxation, notices, restriction, pan, form-60 |

> Kosha Financial and Nilgiri Bank are fictional. The regulations cited are real; nothing here is legal or compliance advice.

## Revision history

| Version | Date | Summary |
|---|---|---|
| 2.0 | 2025-12-20 | Re-cited to the Commercial Banks KYC Directions, 2025; added the 12 June 2025 relaxation for low-risk Customers (one year after the due date or 30 June 2026, whichever is later), Business Correspondent-assisted updation and the three advance intimations and three reminders. |
| 1.3 | 2024-04-01 | Added the partial-freezing steps and the 30-day duty to report changes. |
| 1.2 | 2023-06-05 | Aligned to the April 2023 revision of the Master Direction. |
| 1.0 | 2022-02-21 | First issue. |

## 1 Purpose

This SOP sets out how Kosha Financial Services Private Limited ("Kosha") refreshes the KYC profile of an existing Customer at intervals fixed by risk category (Re-KYC): when it falls due, how the Customer is told, how the refresh is done, and what happens if it is not done. The rules applied are para 42 and para 43 of the Reserve Bank of India (Commercial Banks – Know Your Customer) Directions, 2025 ("the Directions").

## 2 Scope

It applies to every Customer with the Partner Bank, Nilgiri Bank Limited, through Kosha, whatever the KYC type. It does not govern Customers on a `min_kyc` Account who must upgrade within one year (ONB-SOP-003), or the change on a minor attaining majority beyond the refresh step in §6.3.3 (ONB-SOP-009).

## 3 Definitions

| Term | Meaning |
|---|---|
| KYC profile | The record of how identity was verified, the current KYC status and the date the next refresh is due. |
| Due date | The date the next Re-KYC falls due: the same calendar date 2, 8 or 10 years after the account opening or the last KYC updation, whichever is later. |
| Updation deadline | For a low-risk Customer, the date set in section 8; for others, the due date. |
| Positive confirmation | Confirmation of a declared address by an address-verification letter, contact-point verification or delivery of an item to that address. |
| Restriction stages | Kosha's own steps in section 7, not a prescription of the Directions. |

## 4 Roles and responsibilities

| Role | Responsibility |
|---|---|
| Re-KYC team (KYC Operations) | Lists Customers due, sends notices, checks updates, applies restriction stages. |
| Head of KYC Operations | Owns this SOP; approves every closure. |
| Head of KYC Compliance | Reviews risk categories every six months (ONB-SOP-001 §5.8). |
| Customer | Updates KYC when due and tells Kosha of any change within 30 days. |

## 5 Periodicity

| Risk category | Re-KYC interval | Counted from |
|---|---|---|
| `high` | every 2 years | account opening or last KYC updation, whichever is later |
| `medium` | every 8 years | same |
| `low` | every 10 years | same |

The Board-approved KYC policy may require a shorter cycle, a recent photograph or physical presence for particular segments (CMP-POL-001). When a Customer's risk category changes, the due date is recomputed from the date of the last KYC using the new interval. If that date has already passed, the Re-KYC is due on the day of the change.

## 6 Procedure

### 6.1 Identifying Customers due

The system lists, each Monday, every Customer whose due date falls in the next 90 days or is past. Customers with Customer status `closed` are skipped. A `dormant` Customer is still notified and is refreshed on reactivation; an inoperative account (no Customer-initiated activity for 24 months) must be refreshed before it can be operated again.

### 6.2 Notices

Kosha sends at least three advance intimations before the due date and at least three reminders after it. One of each is by letter. Each notice has simple instructions, how to get help and the consequences of not updating, and is logged against the Customer.

| Notice | When | Channel |
|---|---|---|
| Advance intimation 1 | 90 days before the due date | Letter and email |
| Advance intimation 2 | 45 days before | SMS, email, app |
| Advance intimation 3 | 15 days before | SMS, email, app |
| Reminder 1 | 15 days after | SMS, email, app |
| Reminder 2 | 45 days after | Letter and email |
| Reminder 3 | 75 days after | SMS, email, app |

For a low-risk Customer whose deadline is later than the due date (section 8) a further notice goes 30 days before the deadline.

### 6.3 Updation for individuals

#### 6.3.1 No change in KYC information

The Customer confirms by self-declaration through the registered mobile number or email, online or mobile banking, an ATM, or a letter. No document is needed. If the identity document held has expired, it is treated as a fresh KYC (section 6.5).

#### 6.3.2 Change of address only

The Customer gives a self-declaration of the new address. Kosha completes a positive confirmation within two months of receipt. A copy of an OVD or deemed OVD for the new address is taken only if the Board-approved policy requires it. Where the current address differs from the Aadhaar address and the Customer authenticates with Aadhaar, no positive confirmation is needed.

#### 6.3.3 Minor who has turned major

Obtain a fresh photograph and CDD documents under current standards; fresh KYC may be done. The wider change is in ONB-SOP-009 §7.

#### 6.3.4 Aadhaar OTP e-KYC and V-CIP

Updation may be done by Aadhaar OTP e-KYC (non-face-to-face) or by V-CIP (ONB-SOP-002). The limits of ONB-SOP-003 do not apply to updation. The mobile number used for Aadhaar authentication must match the mobile number in the profile.

#### 6.3.5 Business Correspondent-assisted updation

A Business Correspondent may collect the declaration after biometric e-KYC and gives the Customer an acknowledgement. The Partner Bank remains responsible.

### 6.4 Sole proprietors

No change: self-declaration of the proprietor through the registered email or mobile and a confirmation that the business-activity proof is still current. Change in the proprietor's or the business's details: a process equal to onboarding (ONB-SOP-001 and CMP-SOP-004).

### 6.5 Verification, acknowledgement and records

1. Documents are checked to current CDD standards even where nothing has changed; if they do not meet the standard, treat the update as fresh KYC.
2. The PAN is verified with the issuing authority.
3. The Customer receives an acknowledgement with the date of receipt, and a message giving the date the update was recorded.
4. The KYC profile and the CKYC record are updated. Any change made at the Central KYC Registry by another bank is retrieved and applied (ONB-SOP-005 §7).
5. A refresh is never rejected or closed by a system without a reviewer applying mind (ONB-SOP-008 §5).

### 6.6 The Customer's duty

The Customer must send updated documents within 30 days of any change in KYC information; Kosha acknowledges receipt (Prevention of Money-laundering (Maintenance of Records) Rules, 2005, r.9(9B)).

## 7 If the Customer does not update

Kosha's stages count from the updation deadline (the due date, or the later date in section 8). The number of days is the number after the deadline.

| Stage | Day | Action | Customer status |
|---|---|---|---|
| 1 | 90 | No new products, loan disbursements or card limit increases. Reminders continue. | `active` |
| 2 | 150 | Partial Freeze (partial freezing): credits accepted; debits blocked except loan instalments, charges and a transfer of the whole balance to the Customer's own bank account. | `on_hold` |
| 3 | 180 | Closure notice of at least 30 days in writing. Closure follows only after the Head of KYC Operations approves. | `on_hold` |

A Customer who updates at any stage is restored the same day. Closure follows the Prevention of Money-laundering (Maintenance of Records) Rules, 2005, r.10(3): identity records are obtained, failing which the account is closed after due notice. Where the Customer has not given PAN or Form 60, operations may be ceased temporarily only after notice and a chance to be heard; infirm Customers may be given relaxation; a written refusal to give PAN or Form 60 leads to closure (Directions, para 43). Legal holds, `under_investigation` and `deceased_claim_pending` Customers are not processed through these stages; see CS-SOP-006.

## 8 Low-risk Customers: the deadline

A low-risk Customer whose updation is due may continue to transact. The Customer must update within one year of the due date or by 30 June 2026, whichever is later, and Kosha keeps up regular monitoring of the account (CMP-SOP-002). The rule covers updations that had already fallen due before 12 June 2025.

| Due date | One year later | 30 June 2026 | Updation deadline |
|---|---|---|---|
| 1 March 2025 | 1 March 2026 | 30 June 2026 | 30 June 2026 |
| 30 June 2025 | 30 June 2026 | 30 June 2026 | 30 June 2026 |
| 1 July 2025 | 1 July 2026 | 30 June 2026 | 1 July 2026 |
| 1 March 2026 | 1 March 2027 | 30 June 2026 | 1 March 2027 |

If a low-risk Customer is recategorised as `medium` or `high`, section 8 stops applying and the new interval in section 5 governs.

## 9 Exceptions and edge cases

### 9.1 Worked example: due 1 March 2025

A low-risk Customer's KYC fell due on 1 March 2025. One year later is 1 March 2026; 30 June 2026 is later; so the deadline is 30 June 2026. Restriction stages count from 30 June 2026: stage 1 on 28 September 2026 and stage 2 on 27 November 2026. A Customer of this kind who has still not updated after 27 November 2026 is on stage 2 and in `on_hold`.

### 9.2 Worked example: due 1 March 2026

A low-risk Customer's KYC falls due on 1 March 2026. One year later is 1 March 2027, later than 30 June 2026, so the deadline is 1 March 2027. Until 1 March 2027 the Customer may transact normally. Stage 1 would fall on 30 May 2027 and stage 2 on 29 July 2027.

### 9.3 Worked example: medium risk, standard notices

A medium-risk Customer's last KYC was on 1 March 2019, so the due date is 1 March 2027. Advance intimations go on 1 December 2026 (letter and email), 15 January 2027 and 14 February 2027. Reminders go on 16 March, 15 April (letter) and 15 May 2027. Stage 1 starts on 30 May 2027 and stage 2 on 29 July 2027.

### 9.4 Worked example: risk category raised

A Customer was `medium` with last KYC on 10 May 2023. On 2 June 2026 she is recategorised `high`. The recomputed due date is 10 May 2025 (2 years after the last KYC), which has passed, so Re-KYC is due on 2 June 2026. The first notice goes that day; stage 1 counts from 2 June 2026.

### 9.5 Worked example: change of address only

A Customer sends a self-declaration of a new address on 3 November 2026. Kosha has two months, until 3 January 2027, for a positive confirmation. No new OVD is needed unless the Board-approved policy asks for one.

### 9.6 Other cases

- Customer ignores the three notices and the three reminders: stage 1 follows; closure only after a written notice, never by the system alone.
- Customer sends an SMS link "to update KYC": Kosha's notices never carry a link that asks for card details, OTP or PIN; see CS-FAQ-008.
- Aadhaar OTP updation from a mobile that is not on the profile: refused until the profile mobile is corrected.

## 10 Records

Notices sent, acknowledgements, declarations and stage decisions are retained under CMP-POL-006: identity records for five years after the Account is closed or the relationship ends, whichever is later.

## 11 Related documents

- ONB-SOP-001 Digital Onboarding SOP
- ONB-SOP-002 Video-KYC (V-CIP) Procedure
- ONB-SOP-005 CKYC Upload and Download SOP
- ONB-SOP-008 Onboarding Rejection Handling
- ONB-SOP-009 Minor Accounts SOP
- CMP-POL-006 Record Retention Policy (PMLA)
- CMP-SOP-004 Customer Due Diligence and Enhanced Due Diligence SOP

## 12 Regulatory references

| Topic | Reference |
|---|---|
| Periodicity 2, 8, 10 years; modes of updation; notices; 30-day duty | Commercial Banks – KYC Directions, 2025, para 42 |
| Low-risk deadline (one year after due date or 30 June 2026) | para 42(2); KYC (Amendment) Directions, 2025, 12 June 2025 |
| PAN or Form 60 for existing customers | para 43 |
| No rejection without application of mind | para 18 |
| Closure after due notice; duty to report changes | Prevention of Money-laundering (Maintenance of Records) Rules, 2005, r.10(3), r.9(9B) |
