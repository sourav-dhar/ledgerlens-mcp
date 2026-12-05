# Disputes and Chargebacks SOP

| Document control | |
|---|---|
| Document code | RSK-SOP-002 |
| Version | 3.0 |
| Status | Effective |
| Effective date | 2026-07-06 |
| Review due | 2027-07-06 |
| Department | Risk |
| Document type | SOP |
| Owner | Head of Disputes |
| Approver | Chief Risk Officer |
| Classification | Internal |
| Regulatory references | Reserve Bank of India (Commercial Banks – Responsible Business Conduct) Directions, 2025 (RBI/2025-26/170, 28 November 2025), paras 64-76 (customer protection in unauthorised electronic banking transactions; carried over from the circular of 6 July 2017); Responsible Business Conduct Third Amendment Directions, 2026, inserting paras 76A-76V (fraudulent electronic banking transactions, from 1 January 2027); Authentication Mechanisms for Digital Payment Transactions Directions, 2025 (25 September 2025; comply by 1 April 2026); Reserve Bank – Integrated Ombudsman Scheme, 2021 and Reserve Bank – Integrated Ombudsman Scheme, 2026 (in force 1 July 2026) |
| Tags | disputes, chargeback, customer-liability, shadow-credit, unauthorised, small-value-compensation, upi-odr |

## Revision history

| Version | Date | Summary |
|---|---|---|
| 3.0 | 2026-07-06 | Added the regime for fraudulent electronic banking transactions from 1 January 2027 (5 calendar days, small-value compensation scheme); re-cited to the 2025 Responsible Business Conduct Directions; added the authentication-compliance rule. |

> Kosha Financial and Nilgiri Bank are fictional. The regulations cited are real; nothing here is legal or compliance advice.

## 1 Purpose

This SOP governs how Kosha Financial Services Private Limited ("Kosha") receives, investigates and resolves a Customer's Dispute about a Transaction, and how it decides who bears the loss on an unauthorised or fraudulent electronic banking transaction (EBT). The Disputes team follows it; LedgerLens users follow it when they ask for a Transaction review or open a Dispute.

## 2 Scope

It covers Transactions on Accounts and cards of Nilgiri Bank Limited (the "Partner Bank") served by Kosha. Failed transactions where the Customer is owed a TAT compensation are in RSK-SOP-003. Frauds against the bank as such are classified under RSK-POL-001, account takeovers are run under RSK-RBK-005, and mule accounts under RSK-PBK-004. Kosha distributes only debit cards, so the rules for credit cards in the Directions do not arise.

## 3 Definitions

| Term | Meaning |
|---|---|
| Dispute reason | One of `unauthorised`, `goods_not_received`, `duplicate`, `amount_mismatch`, `failed_but_debited`, `credit_not_received` |
| Shadow credit | A provisional credit of the disputed amount to the Account, value-dated to the Transaction date, while the investigation runs |
| Working day | For the liability and shadow-credit counts, a day on which the Customer's home branch is open under its working schedule: this is the RBI's own method and it can differ from Kosha's working day (CORP-GDL-006) |
| Third-party breach | A loss where the fault lies neither with the bank nor with the Customer, but somewhere else in the system |
| Fraudulent EBT (from 1 January 2027) | An unauthorised EBT, plus a Transaction run by a third party using credentials obtained by deception, or approved under coercion or duress |

## 4 Roles and responsibilities

| Role | Responsibility |
|---|---|
| L1 support | Log the Dispute, give the complaint number and timestamp, never decide liability |
| L2 disputes specialist | Classify the reason, decide shadow credit, investigate, resolve |
| Head of Disputes | Owns the SOP; signs off liability beyond the Table 1 cap and every payment under the 2027 scheme |
| Head of Fraud Operations | Takes over where fraud or takeover is suspected (RSK-RBK-005) |
| Chief Risk Officer | Approves changes; receives monthly dispute metrics |

## 5 Procedure

### 5.1 Intake and reason codes

1. Record the complaint number and its timestamp immediately. The Dispute is `raised`, then `acknowledged`.
2. Select exactly one reason from the table and note the default route.

| Dispute reason | Typical case | Route |
|---|---|---|
| `unauthorised` | Customer did not make or approve the Transaction | Liability test in 5.3 or 5.4, shadow credit in 5.5 |
| `goods_not_received` | Paid a merchant, nothing delivered | Merchant contact, then chargeback (5.8) |
| `duplicate` | Same payment taken twice | Merchant reversal, then chargeback |
| `amount_mismatch` | Charged more than the slip or invoice | Merchant evidence, then chargeback |
| `failed_but_debited` | Debited, failed at the other end | RSK-SOP-003, not a chargeback |
| `credit_not_received` | Expected credit never arrived | Rail enquiry, RSK-SOP-003 if it is a credit that failed |

3. Ask the Customer to block the card at once if a card is involved (CS-SOP-004) and, for a suspected fraud, to report on 1930 or the National Cybercrime Reporting Portal.

### 5.2 Which regime applies

The regime depends on the date of the Transaction, not the date of the complaint. A fraudulent EBT that occurred **on or after 1 January 2027** follows 5.4. Anything earlier follows 5.3, even if reported after 1 January 2027.

### 5.3 Customer liability for unauthorised EBTs occurring up to 31 December 2026

| Situation | Customer liability |
|---|---|
| Contributory fraud, negligence or deficiency of the bank, whether or not the Customer reports | Zero |
| Third-party breach, Customer reports within 3 working days of receiving the bank's communication | Zero |
| Third-party breach, reported in 4 to 7 working days | The lower of the Transaction value and the Table 1 cap |
| Reported after 7 working days | As the Board-approved policy of the Partner Bank decides (never above the Transaction value) |
| Customer negligence (for example, sharing an OTP or PIN) | Customer bears the entire loss until the report; the bank bears any loss after the report |

**Counting.** Working days follow the home branch's schedule and exclude the date on which the Customer received the communication. Day 1 is the next working day.

**Table 1: cap per Transaction for a third-party breach reported in 4 to 7 working days.**

| Account | Cap |
|---|---|
| BSBD account | ₹5,000 |
| `savings_regular`, `savings_salary` and other savings accounts | ₹10,000 |
| `current` account of an MSME, or of an individual with average balance or limit up to ₹25 lakh | ₹10,000 |
| Any other current account | ₹25,000 |

SMS alerts are mandatory for every EBT, and reporting channels run 24 x 7. The burden of proving customer liability is on the bank.

### 5.4 Fraudulent EBTs occurring from 1 January 2027

| Item | Rule |
|---|---|
| Zero liability, bank fault | Contributory fraud, negligence or deficiency of the bank, whether or not reported; full reversal |
| Zero liability, third-party breach | Reported within **5 calendar days** of the occurrence |
| Later reports | As the Board-approved policy decides; the Table 1 cap no longer applies |
| Customer negligence | Customer bears the loss until reporting; except amounts covered by the small-value compensation scheme below |
| Counting | Calendar days; no working-day count |
| Resolution | **45 calendar days** domestic, **60** cross-border, from the complaint |
| SMS alerts | Mandatory above ₹500; free optional below; email as well where registered |
| Burden of proof | On the bank, which must also classify each complaint |

**Small-value compensation scheme.** For fraudulent EBTs occurring within one year of 1 January 2027:

| Parameter | Value |
|---|---|
| Who | Individuals including sole proprietors, bona fide victims; once in a lifetime; one holder only on a joint account |
| Gross loss | Up to **₹50,000** |
| Reporting condition | To the bank **and** to NCRP or 1930, within **5 calendar days** |
| Amount | **85% of net loss (gross loss less recoveries), or ₹25,000, whichever is less** |
| Payment | Within **5 calendar days** of a valid application |
| Funding, domestic, loss below ₹29,412 | RBI 65%, the Customer's bank 10%, the beneficiary bank 10% of the loss |
| Funding, domestic, loss ₹29,412 to ₹50,000 | RBI ₹19,118; Customer's bank ₹2,941; beneficiary bank ₹2,941 (total ₹25,000) |

If a recovery arrives later, the compensation is recalculated and the surplus is shared among the Customer, RBI and the banks.

### 5.5 Shadow credit

1. For an unauthorised EBT, credit the disputed amount to the Account within **10 working days** of the Customer's notification, value-dated to the Transaction date, without waiting for any insurance claim.
2. The 2027 text sets a shorter period (5 calendar days) only for credit-card complaints. Kosha issues none, so 10 working days stays for its Customers unless the Partner Bank directs otherwise.
3. Shadow credit is not a finding of liability. If the investigation later finds Customer liability, the credit is reversed with a written reason.

### 5.6 Investigation and resolution

1. Status moves `under_investigation`, then `chargeback_raised` where relevant, ending `resolved_customer_favour`, `resolved_merchant_favour`, `auto_reversed`, `withdrawn` or `closed`. Use `awaiting_customer_info` only while waiting on the Customer, and say what is needed.
2. Resolve within the period the Board has set, not over **90 days** from receipt (regime 5.3). If liability cannot be decided within that period, pay the Customer the compensation the liability rules provide for.
3. Under 5.4 the limit is 45 calendar days (60 cross-border).

### 5.7 UPI disputes

Raise through NPCI's online dispute resolution (ODR) system. Response times between banks are set by NPCI circulars in force on the day; the Disputes team checks the current circular before quoting any figure to a Customer, and this SOP states none.

### 5.8 Card chargebacks

Debit-card chargebacks go through the card network (RuPay or Visa) under its rules, which set the filing and response periods. Those periods are network rules, not RBI rules, and are not stated here; use the Partner Bank's current network manual.

### 5.9 Authentication failures

From 1 April 2026 domestic digital payments require at least two distinct factors, one of them dynamic. If a loss arises from a Transaction processed without that, the issuer compensates the Customer in full without demur. Disputes records "non-compliant authentication" as the cause and informs the Head of Disputes the same day.

### 5.10 Escalation

A Customer not satisfied gets a written reply within 30 days, then the Partner Bank's Internal Ombudsman and the RBI Ombudsman (toll-free 14448). See LGL-POL-004. The Integrated Ombudsman Scheme, 2021 applied until 30 June 2026 and the 2026 scheme from 1 July 2026.

## 6 Exceptions and edge cases

1. **Reported on working day 4.** Zero liability is lost; the cap in Table 1 applies (₹10,000 on an ordinary savings account).
2. **Transaction on 30 December 2026, reported 4 January 2027.** The Transaction date decides: regime 5.3 and working-day counting apply, not the 5-calendar-day rule.
3. **Customer negligent but a bona fide victim (from 2027).** The Customer bears the loss, except the amount covered by the scheme if both reports were made within 5 calendar days.
4. **Reported to the bank but not NCRP or 1930.** No scheme compensation; only the liability rules apply.
5. **Loss above ₹50,000.** Outside the scheme (₹50,001 is outside); the liability rules apply alone.
6. **No SMS alert sent by the bank.** Bank deficiency: zero liability whether or not the Customer reports.
7. **Dispute not settled by the 90th day.** Pay the compensation the liability rules provide; do not extend.

## 7 Worked examples

**7.1 Counting working days.** The Customer's SMS alert arrives Thursday 3 December 2026; the home branch works Monday to Friday. Day 1 is Friday 4, day 2 Monday 7, day 3 Tuesday 8, day 4 Wednesday 9, day 7 Monday 14, day 8 Tuesday 15 December. A third-party-breach report on Tuesday 8 December means zero liability. On Wednesday 9 December on a ₹18,000 loss, liability is the lower of ₹18,000 and ₹10,000 = **₹10,000**; on a ₹6,000 loss it is **₹6,000**. On a BSBD account the cap is ₹5,000. On Tuesday 15 December the Board-approved policy decides.

**7.2 Shadow credit date.** The Customer notifies a ₹18,000 unauthorised transfer on Monday 7 December 2026. Ten working days, counted the RBI's way on a home branch that works Monday to Friday and excluding the date of notification, end on Monday 21 December 2026. The credit is value-dated to the Transaction date. The 90-day resolution limit ends on 7 March 2027.

**7.3 Small-value compensation, ₹20,000.** A caller deceives the Customer into approving a UPI payment of ₹20,000 on 12 January 2027 (or the Customer shares an OTP), so the Customer would otherwise bear the loss; the Customer reports to the bank and on 1930 on 14 January. Compensation = 85% × ₹20,000 = **₹17,000**, funded RBI 65% = ₹13,000, the Customer's bank 10% = ₹2,000, the beneficiary bank 10% = ₹2,000.

**7.4 Small-value compensation with recovery.** Gross loss ₹40,000; ₹6,000 is recovered. Net loss = ₹34,000; 85% = ₹28,900; the cap is ₹25,000, so compensation is **₹25,000**. At a gross loss of ₹29,412, 85% is about ₹25,000 (₹25,000.20); above that the cap bites.

**7.5 Five calendar days.** A fraud occurs on Sunday 3 January 2027 through a third-party breach. A report by 8 January 2027 gives zero liability; a report on 9 January is a later report, decided under Board policy.

## 8 Records

Keep the Dispute, the reason, the complaint number and timestamp, shadow credit and reversal entries, scheme applications and bank reimbursement claims (quarterly, within 30 calendar days of quarter end) and keep scheme records two years after the scheme closes.

## 9 Related documents

- RSK-SOP-003 Failed-Transaction TAT and Compensation SOP
- RSK-RBK-005 Account Takeover Response Runbook
- RSK-POL-001 Fraud Risk Management Policy
- CS-SOP-004 Card Block and Unblock SOP
- LGL-POL-004 Grievance Redressal Policy
- LGL-POL-001 Savings Account Terms and Conditions

## 10 Regulatory references

Responsible Business Conduct Directions, 2025, paras 66-75 (SMS alerts, zero and limited liability, counting, shadow reversal, 90 days, burden of proof); RBC Third Amendment Directions, 2026, paras 76C-76U and Annex II; Authentication Mechanisms Directions, 2025.
