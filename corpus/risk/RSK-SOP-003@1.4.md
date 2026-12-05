# Failed-Transaction TAT and Compensation SOP

| Document control | |
|---|---|
| Document code | RSK-SOP-003 |
| Version | 1.4 |
| Status | Superseded |
| Effective date | 2023-01-02 |
| Review due | 2024-01-02 |
| Department | Risk |
| Document type | SOP |
| Owner | Head of Payment Operations |
| Approver | Chief Risk Officer |
| Classification | Internal |
| Regulatory references | RBI circular, Harmonisation of Turn Around Time (TAT) and customer compensation for failed transactions using authorised Payment Systems (RBI/2019-20/67, DPSS.CO.PD No.629/02.01.014/2019-20, 20 September 2019, effective 15 October 2019), Annex paras 1-6; Reserve Bank – Integrated Ombudsman Scheme, 2021 (notified 12 November 2021), as referred to in para 6 of the 2019 circular |
| Tags | failed-transaction, tat, compensation, auto-reversal, upi, imps, atm, nach, credit-delayed |

## Revision history

| Version | Date | Summary |
|---|---|---|
| 1.4 | 2023-01-02 | Annual review; T+n counted in working days; compensation per working day of delay. |
| 1.3 | 2022-01-03 | Ombudsman references moved to the Integrated Ombudsman Scheme, 2021. |

> Kosha Financial and Nilgiri Bank are fictional. The regulations cited are real; nothing here is legal or compliance advice.

## 1 Purpose

This SOP tells Payment Operations, L2 payment specialists and LedgerLens users how to apply the Reserve Bank of India's turnaround times (TAT) for failed transactions on authorised payment systems, how to compute the compensation owed when a TAT is missed, and how to pay it. The source is the RBI circular of 20 September 2019. Compensation is paid **suo moto**: the Customer does not have to claim it.

## 2 Scope

The SOP covers domestic transactions of Kosha's Customers on UPI, IMPS, card (including PoS and card-not-present), ATM, AEPS, APBS, NACH and PPI rails, where the Customer's Account is debited and the transaction fails, or a credit fails or is delayed. Cross-border transactions are out of scope: the table applies only where both originator and beneficiary are in India. Unauthorised transactions are not failed transactions; they follow RSK-SOP-002.

## 3 Definitions

| Term | Meaning |
|---|---|
| `T` | The date of the transaction |
| `R` | The date on which the reversal is concluded and the funds reach the issuer or originator, and then the Customer's Account |
| TAT | The outer limit, in days after `T`, within which auto-reversal must be done |
| Days of delay | The number of **working days** (Kosha's convention, below) after `T` + n up to and including `R`; zero means the TAT was met |
| Compensation | ₹100 (10,000 paise) for each day of delay, which Kosha counted in working days; the circular states no upper limit |
| `credit_delayed` | Transaction status: the Customer's Account is debited but the beneficiary bank has not yet credited the recipient |
| `deemed_success` | UPI status: treated as successful because the beneficiary bank timed out after the network approved it, pending confirmation or reversal |

**Working days.** The circular does not say "working days". Kosha counted `T+n` and days of delay in working days as its own convention at the time: a working day is every day except Sundays, the second and fourth Saturdays and public holidays on the Partner Bank's holiday list (CORP-GDL-006), as shown on Payment Operations' settlement calendar. `T+1` is the next working day after `T`.

## 4 Roles and responsibilities

| Role | Responsibility |
|---|---|
| Head of Payment Operations | Owns the SOP, the compensation run and recoveries from counterparties |
| Payment Operations analysts (L3) | Run the daily TAT breach report; post compensation; raise recoveries |
| L2 payment specialist | Decide edge cases in section 6; approve any payment outside the table |
| L1 support | Tell the Customer the TAT and the status; never promise compensation before the breach report confirms it |
| Chief Risk Officer | Receives the monthly compensation figure |

## 5 Procedure

### 5.1 Identify the failed transaction

1. A transaction qualifies when the Account is debited and the transaction has `failed`, `timed_out`, or remains `credit_delayed` or `pending` past its TAT, or when a credit that should have arrived has not.
2. Failed transactions include credits that fail for lack of full information and delayed reversals. A transaction that fails before any debit, so that the Customer has lost nothing, is not within this SOP.
3. Use RRN (UPI, card) or UTR (IMPS, NEFT, RTGS) to find the leg held by the counterparty.

### 5.2 TAT and compensation table

| Row | Rail and incident | Auto-reversal TAT | Compensation |
|---|---|---|---|
| 1a | ATM including micro-ATM: debited, cash not dispensed | Pro-active reversal within `T+5` | ₹100 per day beyond `T+5` |
| 2a | Card-to-card: debited, beneficiary card not credited | `T+1` | ₹100 per day beyond `T+1` |
| 2b | PoS card-present, including cash at PoS: debited, no confirmation at merchant (no charge slip) | `T+5` | ₹100 per day beyond `T+5` |
| 2c | Card-not-present e-commerce: debited, no confirmation at merchant | `T+5` (same cell as 2b) | ₹100 per day beyond `T+5` |
| 3a | IMPS: debited, beneficiary not credited | Beneficiary bank auto-reverses by `T+1` | ₹100 per day beyond `T+1` |
| 4a | UPI transfer: debited, beneficiary not credited | Beneficiary bank auto-reverses by `T+1` | ₹100 per day beyond `T+1` |
| 4b | UPI merchant payment: debited, no merchant confirmation | `T+5` | ₹100 per day beyond `T+5` |
| 5a | AEPS including Aadhaar Pay: debited, no merchant confirmation | Acquirer credit adjustment within `T+5` | ₹100 per day beyond `T+5` |
| 5b | AEPS: debited, beneficiary not credited | Same as 5a | Same as 5a |
| 6a | APBS: delay in crediting the beneficiary | Reverse within `T+1` | ₹100 per day beyond `T+1` |
| 7a | NACH: delay in crediting the beneficiary, or reversal | Reverse within `T+1` | ₹100 per day beyond `T+1` |
| 7b | NACH: debited despite a revoked mandate | Customer's bank responsible; resolve within `T+1` | None stated |
| 8a | PPI off-us | Rules of the underlying system | Rules of the underlying system |
| 8b | PPI on-us: beneficiary PPI not credited, or PPI debited with no merchant confirmation | Reversal in the remitter's account within `T+1` | ₹100 per day beyond `T+1` |

NEFT and RTGS are not in this table. Their returns follow the rules of those systems as notified from time to time; an L2 specialist applies them and records the rule used.

### 5.3 Source of the table

The table is that of RBI circular RBI/2019-20/67 of 20 September 2019, effective 15 October 2019, which applies to banks and non-bank payment system participants alike. Para 6 of the circular refers customers who are not redressed within the TAT to the Integrated Ombudsman Scheme, 2021. This SOP is reviewed every year against that circular.

### 5.4 Compute the compensation

1. Read `T` from the transaction date (UTC timestamp converted to the IST date).
2. Take n from the table row and count n working days after `T`.
3. Days of delay = the working days from the day after that date up to and including `R`. If `R` is on or before that date, nothing is owed.
4. Compensation in paise = days of delay × 10,000. It is per day, not per rupee of the amount.
5. A reversal received from the beneficiary end must be passed to the Customer on the same day the funds are received. Any further working days between receipt and Customer credit count as delay.

### 5.5 Pay without a claim

1. The daily TAT breach report lists every debited transaction not reversed by its TAT. Payment Operations posts the compensation as a separate credit with the narration "TAT compensation" within two working days of the reversal, and the Customer is told in the app.
2. The credit goes to the Customer who bore the delay. Per the circular (Annex para 1), for a credit-push transfer where the debit happened but the beneficiary was not credited, the penalty goes to the beneficiary; for delay in initiation at the originator bank, it goes to the originator. Where the transfer is reversed to Kosha's Customer as remitter, that Customer receives it.
3. Where the delay lies at a counterparty, Kosha still pays the Customer first and Payment Operations raises the recovery under the network rules.

### 5.6 Customers not redressed within TAT

A Customer not redressed within the TAT may complain under the Integrated Ombudsman Scheme, 2021. The written reply to a complaint is due within 30 days of receipt; see LGL-POL-004 for the full ladder and RSK-SOP-002 for disputes that are not failed transactions.

## 6 Exceptions and edge cases

1. **NACH debit after a revoked mandate (row 7b).** The Customer's bank is responsible and resolves within `T+1`. The table states no per-day compensation. The Customer may also have a dispute reason `unauthorised`, which follows RSK-SOP-002.
2. **`credit_delayed` versus `failed`.** `credit_delayed` is a live state: the debit stands and the credit may still arrive. If the beneficiary is credited within `T+1`, nothing is owed. If it is still `credit_delayed` after the TAT, the clock runs. A `failed` transaction with no debit owes nothing.
3. **`deemed_success`.** The status is not a failure. If the beneficiary bank later confirms failure and a reversal follows, the TAT is counted from `T`, not from the date of confirmation.
4. **PPI wallet paying a merchant on UPI rails.** Use row 4b (`T+5`). A purely on-us wallet transaction uses row 8b (`T+1`).
5. **Cross-border card transaction.** Out of scope.
6. **Failed credit caused by a wrong IFSC supplied by the Customer.** The circular excludes reasons attributable to the Customer but includes credits that fail for lack of full information. How the two apply to a wrong IFSC is not settled; the L2 specialist records the decision and the Head of Payment Operations reviews it monthly. Do not pay by default.
7. **Reversal credited over a weekend.** Funds reach Kosha on Friday 9 December 2022 but are credited to the Customer on Monday 12 December. Saturday 10 December is a second Saturday, so Monday is the next working day and one working day of delay counts (5.4 step 5).

## 7 Worked examples

**7.1 UPI transfer.** A Customer sends a UPI transfer on Monday 5 December 2022; the Account is debited and the beneficiary is not credited. TAT is `T+1` = Tuesday 6 December. The reversal is credited on Friday 9 December. Days of delay = 3 (Wed, Thu, Fri). Compensation = 3 × ₹100 = **₹300**, credited without a complaint.

**7.2 UPI transfer across a weekend.** A UPI transfer is debited on Thursday 8 December 2022 and not credited. TAT is `T+1` = Friday 9 December. The reversal is credited on Tuesday 13 December. Saturday 10 December is a second Saturday and Sunday 11 December is a Sunday, so neither counts. Working days of delay = 2 (Monday 12 and Tuesday 13). Compensation = **₹200**.

**7.3 ATM.** On Friday 2 December 2022 an ATM debits ₹5,000 and dispenses no cash (assume no Partner Bank holiday in the period). Saturday 3 December is a first Saturday and counts, so `T+5` working days = Thursday 8 December (Saturday 3, Monday 5, Tuesday 6, Wednesday 7, Thursday 8). The reversal concludes on Wednesday 14 December. Working days of delay = 4 (Friday 9, Monday 12, Tuesday 13, Wednesday 14; Saturday 10 is a second Saturday). Compensation = **₹400**. The compensation does not depend on the ₹5,000.

**7.4 NACH.** A NACH debit of ₹2,400 on Tuesday 6 December 2022 is made after the Customer revoked the mandate. Row 7b applies: Kosha's Customer is told the Customer's bank is responsible and the item is resolved by Wednesday 7 December. No per-day compensation is stated, so none is paid under this SOP.

**7.5 No compensation.** A UPI transfer on Monday 12 December 2022 is `credit_delayed`; the beneficiary bank credits the beneficiary on Tuesday 13 December. TAT was met: nothing is owed and nothing needs reversing.

## 8 Records

Keep the daily TAT breach report, the compensation posting and the counterparty recovery reference with the transaction for the period set in CMP-POL-006. The monthly compensation total goes to the Chief Risk Officer.

## 9 Related documents

- RSK-SOP-002 Disputes and Chargebacks SOP
- LGL-POL-004 Grievance Redressal Policy
- CS-GDL-005 Complaint Categorisation Guide
- CS-PBK-001 Support Tiering Playbook

## 10 Regulatory references

RBI circular of 20 September 2019 (RBI/2019-20/67), Annex paras 1-6; Integrated Ombudsman Scheme, 2021.
