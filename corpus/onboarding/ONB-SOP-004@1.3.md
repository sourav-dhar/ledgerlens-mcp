# Periodic Re-KYC SOP

| Document control | |
|---|---|
| Document code | ONB-SOP-004 |
| Version | 1.3 |
| Status | Superseded |
| Effective date | 2024-04-01 |
| Review due | 2025-04-01 |
| Department | Onboarding |
| Document type | SOP |
| Owner | Head of KYC Operations |
| Approver | Chief Compliance Officer |
| Classification | Internal |
| Regulatory references | Master Direction – Know Your Customer (KYC) Direction, 2016 (DBR.AML.BC.No.81/14.01.001/2015-16, 25 February 2016), para 38 (periodic updation); Master Direction – Know Your Customer (KYC) Direction, 2016, para 39 (PAN or Form 60 for existing customers) and para 11 (Customer Acceptance Policy); Prevention of Money-laundering (Maintenance of Records) Rules, 2005, r.9(9B) and r.10(3) |
| Tags | re-kyc, periodic-updation, risk-category, notices, partial-freezing, pan, form-60 |

## Revision history

| Version | Date | Summary |
|---|---|---|
| 1.3 | 2024-04-01 | Added the partial-freezing steps and the 30-day duty to report changes. |
| 1.2 | 2023-06-05 | Aligned to the April 2023 revision of the Master Direction. |
| 1.0 | 2022-02-21 | First issue. |

> Kosha Financial and Nilgiri Bank are fictional. The regulations cited are real; nothing here is legal or compliance advice.

## 1 Purpose

This SOP sets out how Kosha Financial Services Private Limited ("Kosha") refreshes the KYC profile of an existing Customer at intervals fixed by risk category (Re-KYC): when it falls due, how the Customer is told, how the refresh is done, and what happens if it is not done. The rules applied are para 38 and para 39 of the Reserve Bank of India Master Direction – Know Your Customer (KYC) Direction, 2016 ("the Master Direction").

## 2 Scope

It applies to every Customer with the Partner Bank, Nilgiri Bank Limited, through Kosha, whatever the KYC type. It does not govern Customers on a `min_kyc` Account who must upgrade within one year (ONB-SOP-003), or the change on a minor attaining majority beyond the refresh step in §6.3.3 (ONB-SOP-009).

## 3 Definitions

| Term | Meaning |
|---|---|
| KYC profile | The record of how identity was verified, the current KYC status and the date the next refresh is due. |
| Due date | The date the next Re-KYC falls due: the same calendar date 2, 8 or 10 years after the account opening or the last KYC updation, whichever is later. |
| Updation deadline | For a low-risk Customer, the date set in section 8; for others, the due date. |
| Positive confirmation | Confirmation of a declared address by an address-verification letter, contact-point verification or delivery of an item to that address. |
| Restriction stages | Kosha's own steps in section 7, not a prescription of the Master Direction. |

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

Kosha sends one advance intimation before the due date and one reminder after it. The reminder is by letter. Each notice has simple instructions and says what happens if the Customer does not update, and is logged against the Customer.

| Notice | When | Channel |
|---|---|---|
| Advance intimation | 60 days before the due date | SMS, email, app |
| Reminder | 30 days after the due date | Letter and email |

### 6.3 Updation for individuals

#### 6.3.1 No change in KYC information

The Customer confirms by self-declaration through the registered mobile number or email, online or mobile banking, an ATM, or a letter. No document is needed. If the identity document held has expired, it is treated as a fresh KYC (section 6.5).

#### 6.3.2 Change of address only

The Customer gives a self-declaration of the new address. Kosha completes a positive confirmation within two months of receipt. A copy of an OVD or deemed OVD for the new address is taken only if the Board-approved policy requires it. Where the current address differs from the Aadhaar address and the Customer authenticates with Aadhaar, no positive confirmation is needed.

#### 6.3.3 Minor who has turned major

Obtain a fresh photograph and CDD documents under current standards; fresh KYC may be done. The wider change is in ONB-SOP-009 §7.

#### 6.3.4 Aadhaar OTP e-KYC and V-CIP

Updation may be done by Aadhaar OTP e-KYC (non-face-to-face) or by V-CIP (ONB-SOP-002). The limits of ONB-SOP-003 do not apply to updation. The mobile number used for Aadhaar authentication must match the mobile number in the profile.

#### 6.3.5 Business Correspondents

Updation is accepted only directly from the Customer, through the channels above or at a Partner Bank branch. A Business Correspondent may not collect declarations.

### 6.4 Sole proprietors

No change: self-declaration of the proprietor through the registered email or mobile and a confirmation that the business-activity proof is still current. Change in the proprietor's or the business's details: a process equal to onboarding (ONB-SOP-001 and CMP-SOP-004).

### 6.5 Verification, acknowledgement and records

1. Documents are checked to current CDD standards even where nothing has changed; if they do not meet the standard, treat the update as fresh KYC.
2. The PAN is verified with the issuing authority.
3. The Customer is told of the update through the usual account alerts.
4. The KYC profile and the CKYC record are updated. Any change made at the Central KYC Registry by another bank is retrieved and applied (ONB-SOP-005 §7).
5. A refresh is never closed out by a system alone; the Head of KYC Operations approves every closure (section 7).

### 6.6 The Customer's duty

The Customer must send updated documents within 30 days of any change in KYC information; Kosha acknowledges receipt (Prevention of Money-laundering (Maintenance of Records) Rules, 2005, r.9(9B)).

## 7 If the Customer does not update

Kosha's stages count from the due date. The number of days is the number after the due date.

| Stage | Day | Action | Customer status |
|---|---|---|---|
| 1 | 90 | No new products, loan disbursements or card limit increases. Kosha continues to contact the Customer. | `active` |
| 2 | 150 | Partial Freeze (partial freezing): credits accepted; debits blocked except loan instalments, charges and a transfer of the whole balance to the Customer's own bank account. | `on_hold` |
| 3 | 180 | Closure notice of at least 30 days in writing. Closure follows only after the Head of KYC Operations approves. | `on_hold` |

A Customer who updates at any stage is restored the same day. Closure follows the Prevention of Money-laundering (Maintenance of Records) Rules, 2005, r.10(3): identity records are obtained, failing which the account is closed after due notice. Where the Customer has not given PAN or Form 60, operations may be ceased temporarily only after notice and a chance to be heard; infirm Customers may be given relaxation; a written refusal to give PAN or Form 60 leads to closure (Master Direction, para 39). Legal holds, `under_investigation` and `deceased_claim_pending` Customers are not processed through these stages; see CS-SOP-006.

## 8 Low-risk Customers

A low-risk Customer is treated like any other Customer. The due date is the deadline, and there is no period of grace after it: the notices in section 6.2 and the stages in section 7 count from the due date. Regular monitoring of the account continues (CMP-SOP-002).

| Risk category | Due date | Updation deadline |
|---|---|---|
| `low` | 1 March 2025 | 1 March 2025 |
| `medium` | 1 August 2024 | 1 August 2024 |
| `high` | 1 September 2024 | 1 September 2024 |

If a low-risk Customer is recategorised as `medium` or `high`, the new interval in section 5 governs.

## 9 Exceptions and edge cases

### 9.1 Worked example: low risk, due 1 March 2025

A low-risk Customer's KYC falls due on 1 March 2025. There is no grace: the one advance intimation goes on 31 December 2024 (60 days before) and the reminder, by letter, on 31 March 2025 (30 days after). Stage 1 starts on 30 May 2025 (90 days after the due date) and stage 2 on 29 July 2025 (150 days). A low-risk Customer who has not updated is therefore treated no differently from a high-risk one except in the length of the cycle.

### 9.2 Worked example: high risk, due 1 September 2024

A high-risk Customer's last KYC was on 1 September 2022, so the due date is 1 September 2024. The advance intimation goes on 3 July 2024 and the reminder on 1 October 2024. Stage 1 is on 30 November 2024 and stage 2 on 29 January 2025; the closure notice, if needed, goes on 28 February 2025 (180 days) and closure follows no earlier than 30 days later, after approval.

### 9.3 Worked example: medium risk

A medium-risk Customer's last KYC was on 1 August 2016, so the due date is 1 August 2024. The advance intimation goes on 2 June 2024 and the reminder on 31 August 2024. Stage 1 starts on 30 October 2024 and stage 2 on 29 December 2024.

### 9.4 Worked example: risk category raised

A Customer was `medium` with last KYC on 10 May 2020. On 2 April 2024 he is recategorised `high`. The recomputed due date is 10 May 2022 (2 years after the last KYC), which has passed, so Re-KYC is due on 2 April 2024. The first notice goes that day; stage 1 counts from 2 April 2024.

### 9.5 Worked example: change of address only

A Customer sends a self-declaration of a new address on 3 May 2024. Kosha has two months, until 3 July 2024, for a positive confirmation. No new OVD is needed unless the Board-approved policy asks for one.

### 9.6 Other cases

- Customer ignores the advance intimation and the reminder: stage 1 follows; closure only after a written notice, never by the system alone.
- Customer sends an SMS link "to update KYC": Kosha's notices never carry a link that asks for card details, OTP or PIN; see CS-FAQ-008.
- Aadhaar OTP updation from a mobile that is not on the profile: refused until the profile mobile is corrected.

## 10 Records

Notices sent, acknowledgements, declarations and stage decisions are retained under CMP-POL-006: identity records for five years after the Account is closed or the relationship ends, whichever is later.

## 11 Related documents

- ONB-SOP-001 Digital Onboarding SOP
- ONB-SOP-002 Video-KYC (V-CIP) Procedure
- ONB-SOP-005 CKYC Upload and Download SOP
- ONB-SOP-009 Minor Accounts SOP
- CMP-POL-006 Record Retention Policy (PMLA)
- CMP-SOP-004 Customer Due Diligence and Enhanced Due Diligence SOP

## 12 Regulatory references

| Topic | Reference |
|---|---|
| Periodicity 2, 8, 10 years; modes of updation; 30-day duty | Master Direction – KYC Direction, 2016, para 38 |
| PAN or Form 60 for existing customers | para 39 |
| Customer Acceptance Policy | para 11 |
| Closure after due notice; duty to report changes | Prevention of Money-laundering (Maintenance of Records) Rules, 2005, r.10(3), r.9(9B) |
