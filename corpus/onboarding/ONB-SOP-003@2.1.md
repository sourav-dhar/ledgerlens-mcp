# Min-KYC to Full-KYC Upgrade SOP

| Document control | |
|---|---|
| Document code | ONB-SOP-003 |
| Version | 2.1 |
| Status | Effective |
| Effective date | 2026-02-09 |
| Review due | 2027-02-09 |
| Department | Onboarding |
| Document type | SOP |
| Owner | Head of Onboarding Operations |
| Approver | Chief Compliance Officer |
| Classification | Internal |
| Regulatory references | Reserve Bank of India (Commercial Banks – Know Your Customer) Directions, 2025 (RBI/DOR/2025-26/169, 28 November 2025), para 25 (Aadhaar OTP-based e-KYC, non-face-to-face); Reserve Bank of India (Commercial Banks – Know Your Customer) Directions, 2025, para 28 (small accounts); Reserve Bank of India (Commercial Banks – Know Your Customer) Directions, 2025, para 23 (customer due diligence for individuals) and paras 26-27 (V-CIP); Prevention of Money-laundering (Maintenance of Records) Rules, 2005, r.2(1)(fc) and r.9(5) |
| Tags | min-kyc, otp-e-kyc, small-account, upgrade, expiry, v-cip, ckyc |

> Kosha Financial and Nilgiri Bank are fictional. The regulations cited are real; nothing here is legal or compliance advice.

## Revision history

| Version | Date | Summary |
|---|---|---|
| 2.1 | 2026-02-09 | Added the day-by-day reminder schedule, the 80 per cent alert and the rule for CKYC records flagged OTP-based. |
| 2.0 | 2025-12-20 | Re-cited to the Commercial Banks KYC Directions, 2025. |
| 1.1 | 2024-09-02 | Added the small-account section. |
| 1.0 | 2022-03-14 | First issue. |

## 1 Purpose

This SOP governs Accounts that Kosha Financial Services Private Limited ("Kosha") opens on a limited basis: the Aadhaar OTP e-KYC Account (recorded as `min_kyc`) and the small account. It sets the limits, how they are enforced, the reminder schedule, what happens when the validity period ends, and how a Customer is upgraded to full KYC.

## 2 Scope

It applies to every Account held with Nilgiri Bank Limited ("the Partner Bank") through Kosha whose Customer was verified by Aadhaar OTP e-KYC (ONB-SOP-001 §5.4) or opened as a small account (section 9). "Min-KYC" is Kosha's own label. The regulatory names are "Aadhaar OTP-based e-KYC account" (para 25 of the Commercial Banks – KYC Directions, 2025) and "small account" (para 28); Kosha uses both and does not treat them as the same product.

## 3 Definitions and limits

| Item | Aadhaar OTP e-KYC Account (`min_kyc`) | Small account |
|---|---|---|
| Who | A Customer verified by OTP to the Aadhaar-registered mobile, with explicit consent | A person who has no officially valid document (OVD) |
| Balance limit | Aggregate deposit balance, all deposit accounts, up to ₹1,00,000 | Up to ₹50,000 at any time |
| Credit limit | Up to ₹2,00,000 in a financial year (April to March) | Up to ₹1,00,000 in a financial year |
| Debit limit | None specific | Withdrawals and transfers up to ₹10,000 a month |
| Loans | Term loans only, up to ₹60,000 in a year | None |
| Validity | One year | 12 months, extendable by 12 months; reviewed at 24 months |
| Foreign remittance credits | Normal screening applies | Not credited until identity is fully established |
| Grants exempt from balance limit | No | Yes: government grants, welfare benefits and procurement payments |

The validity period starts on the opening date, which is day 1. The last day of validity is day 365; day 366 is the first day after validity. For a small account the first period ends on the day before the first anniversary of opening.

## 4 Roles and responsibilities

| Role | Responsibility |
|---|---|
| Onboarding Operations | Sends reminders, runs upgrade sessions, handles expiry cases. |
| V-CIP Official and Concurrent Auditor | Run and audit upgrade sessions (ONB-SOP-002). |
| Head of Onboarding Operations | Approves any exception to the expiry rule in section 7; there are none for day 366 unless the system failed. |
| Head of KYC Compliance | Reviews monthly the count of `min_kyc` Accounts in the final 60 days. |

## 5 Limit enforcement

1. Limits are checked before each transaction, not after. The check uses the Account's own totals and, for the balance limit, all the Customer's deposit accounts under the same CIF number.
2. A credit that would take the balance above ₹1,00,000, or credits in the financial year above ₹2,00,000, is declined. It is returned through the rail it came on. The Customer is told which limit applied and how to upgrade.
3. Kosha alerts the Customer when balance reaches ₹80,000 or credits in the year reach ₹1,60,000 (80 per cent of each limit).
4. These are product limits, not a Freeze. The Customer status stays `active`. The Customer can still debit the balance.
5. The credit total restarts on 1 April; the balance limit does not.

## 6 Reminders for `min_kyc` Accounts

Reminders go by app notification, SMS and email. Each states the last day of validity in IST.

| Day of validity | Reminder |
|---|---|
| 180 | First: "Upgrade to full KYC; takes about 10 minutes by video." |
| 300 | Second: 65 days remain. |
| 330 | Third: 35 days remain. |
| 350 | Fourth: 15 days remain. A Kosha caller phones on the same day. |
| 360 | Final: 5 days remain; the Customer is offered the next free video slot. |

In the final 10 days (days 356 to 365) upgrade sessions are audited on the day they take place, including Sundays and bank holidays, so that the audit never costs a Customer the last day.

## 7 Expiry and closure

### 7.1 At the end of day 365

A conversion counts only when the Concurrent Auditor has approved it (or, on another path, the record is updated) by 23:59 IST on day 365. On day 366:

1. Every deposit account held under the `min_kyc` verification is closed immediately, including any `fixed_deposit` or `recurring_deposit`. Interest on a term deposit closed this way follows SLS-POL-001.
2. The balance is returned to the account it came from or to a bank account in the Customer's own name that is KYC-compliant.
3. A loan account does not close; it takes no further debits, so there are no further disbursements, and repayments continue.
4. The CIF number is kept. The Customer may open a new Account only through a full-KYC path in ONB-SOP-001.
5. The Customer receives a message and an email stating the date of closure and the amount returned.

### 7.2 Other grounds for closure

The declaration that the Customer holds no other OTP-based account with any bank (ONB-SOP-001 §5.4) is a condition of the Account. If it is shown to be untrue, a reviewer closes the `min_kyc` Account on the same basis as day 366 after notice to the Customer.

## 8 Upgrade paths

### 8.1 V-CIP

The Customer holds a video session under ONB-SOP-002. If Aadhaar is the identity source in the session, the Customer must authenticate with a fresh Aadhaar OTP; the e-KYC done at opening is not reused (Directions, para 25). On approval, the KYC type becomes `v_cip`.

### 8.2 CKYC download

The Customer gives the KYC Identifier and explicit consent, and Kosha retrieves the record (ONB-SOP-005). The record must be a full-KYC record. A record flagged with prefix O (OTP-based) or S (small) is not a full-KYC record and does not complete the upgrade; the Customer is offered V-CIP or the in-person path. A current, compliant full-KYC record sets the KYC type to `ckyc_download` and the Customer is treated as high risk until a video or face-to-face check (ONB-SOP-001 §5.9).

### 8.3 In person or assisted

At a Partner Bank branch or through an authorised Business Correspondent, the Customer presents an OVD (ONB-GDL-006) and PAN. An authorised official completes the checks or Digital KYC. The KYC type becomes `full_kyc`.

### 8.4 What completes the upgrade

The limits are lifted on the day the KYC type changes. Kosha then updates the CKYC record from OTP-based to normal within 7 days of obtaining the updated information (ONB-SOP-005 §7). A re-screening under CMP-SOP-005 runs on the same day.

## 9 Small accounts

1. Kosha does not open small accounts in the app. A small account is opened through the Partner Bank's assisted channel at a branch that works on the core banking system, by a designated officer of the Partner Bank. The Customer gives a self-attested photograph and the officer certifies the signature or thumb impression in the Customer's presence.
2. The limits in section 3 are checked before every transaction.
3. The account may operate for 12 months. It may be extended by 12 months if the Customer shows evidence of having applied for an OVD within the first 12 months. The whole relaxation is reviewed after 24 months.
4. Kosha's rule at month 24: if full KYC is not complete, no further credits are accepted, the balance is paid on request to the Customer's own KYC-compliant account, and the account is closed after 30 days' written notice.
5. A foreign remittance is not credited until identity is fully established by para 23 CDD or V-CIP. The same applies if the account is suspected of money-laundering.
6. If a credit or balance makes the account stop qualifying as a small account, withdrawals within the small-account limits are still allowed.

## 10 Exceptions and edge cases

### 10.1 Worked example: a government grant over the cap

A small account holds ₹10,000 and has received ₹20,000 in credits this financial year. A government grant of ₹60,000 arrives. The balance becomes ₹70,000, above ₹50,000, but the balance limit does not apply to government grants, so the credit posts. The year's credits are ₹80,000, within ₹1,00,000. If an ordinary credit of ₹45,000 arrived next, credits would reach ₹1,25,000 and it would be refused. Kosha applies no grant exemption to a `min_kyc` Account, because the exemption is written into the small-account rules only: a grant of ₹1,20,000 into an Account holding ₹30,000 would make the balance ₹1,50,000 and is declined and returned; the reviewer phones the Customer the same day and offers a video session so that the grant can be resent.

### 10.2 Worked example: day 360 without an upgrade

A Customer opened a `min_kyc` Account on 10 January 2026. Day 360 is Monday 4 January 2027, so five days remain, the last being Saturday 9 January 2027 (day 365). The final reminder goes out and a call is booked. If she completes a video session on Friday 8 January and the auditor approves it that day, the Account becomes `v_cip` with no limits. If the session is only accepted on Saturday evening and the auditor approves at 22:40 IST, it still counts. If no approval exists by 23:59 IST, the Account is closed on Sunday 10 January (day 366) and the balance returned.

### 10.3 Worked example: financial-year reset

A Customer opened a `min_kyc` Account on 20 March 2026 and received ₹1,50,000 in credits before 31 March. From 1 April 2026 the financial-year credit total restarts at zero, so a credit of ₹1,00,000 on 2 April is within the new year's ₹2,00,000. But if the balance is ₹95,000 when it arrives, the balance would be ₹1,95,000, above ₹1,00,000, and the credit is declined.

### 10.4 Other cases

- Customer opens a second OTP e-KYC account at another bank after opening at Kosha: the declaration is false; section 7.2 applies if Kosha learns of it.
- Customer's mobile number registered with Aadhaar changes: alerts go only to the Aadhaar-registered number until the Board-approved change process in CMP-POL-001 §3.1 completes.
- A video session fails because the call dropped on day 363: a fresh session starts (ONB-SOP-002 §6.4); the day-365 deadline does not move.

## 11 Records

The reminder log, each upgrade session, each declined credit and each closure are kept under CMP-POL-006: identity records for five years after the Account is closed or the relationship ends, whichever is later.

## 12 Related documents

- ONB-SOP-001 Digital Onboarding SOP
- ONB-SOP-002 Video-KYC (V-CIP) Procedure
- ONB-SOP-005 CKYC Upload and Download SOP
- ONB-GDL-006 OVD Verification Checklist
- CS-GDL-007 Frozen Account Communication Guide
- SLS-POL-001 Product Catalogue and Schedule of Charges

## 13 Regulatory references

| Topic | Reference |
|---|---|
| Aadhaar OTP e-KYC limits, one-year conversion, no reliance by other banks | Commercial Banks – KYC Directions, 2025, para 25 |
| Small account | para 28; Prevention of Money-laundering (Maintenance of Records) Rules, 2005, r.2(1)(fc) and r.9(5) |
| Full CDD for individuals | para 23 |
| V-CIP | paras 26-27 |
