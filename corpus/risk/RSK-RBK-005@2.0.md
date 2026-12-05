# Account Takeover Response Runbook

| Document control | |
|---|---|
| Document code | RSK-RBK-005 |
| Version | 2.0 |
| Status | Effective |
| Effective date | 2026-07-13 |
| Review due | 2027-07-13 |
| Department | Risk |
| Document type | Runbook |
| Owner | Head of Fraud Operations |
| Approver | Chief Risk Officer |
| Classification | Confidential |
| Regulatory references | Reserve Bank of India (Commercial Banks – Responsible Business Conduct) Directions, 2025, paras 66-75 (SMS alerts, reporting channels, zero and limited liability, shadow reversal); Responsible Business Conduct Third Amendment Directions, 2026, paras 76C-76J and 76M (alerts above ₹500, reporting links, complaint number and timestamp, 5-calendar-day zero liability; from 1 January 2027); Reserve Bank of India (Commercial Banks – Credit Cards and Debit Cards: Issuance and Conduct) Directions, 2025, paras 67-70 (immediate card block and confirmation); Reserve Bank of India (Commercial Banks – Know Your Customer) Directions, 2025, paras 25(6) and 26 (Aadhaar OTP e-KYC accounts; V-CIP for re-verification); CERT-In Directions of 28 April 2022 under s.70B(6) of the Information Technology Act, 2000, Annexure I |
| Tags | account-takeover, sim-swap, containment, cooling-period, card-block, ncrp, 1930, v-cip |

> Kosha Financial and Nilgiri Bank are fictional. The regulations cited are real; nothing here is legal or compliance advice.

## Revision history

| Version | Date | Summary |
|---|---|---|
| 2.0 | 2026-07-13 | Reordered containment steps (channels, then card, then beneficiaries); added timed checklist and the 1 January 2027 liability and compensation rules; added V-CIP recovery path. |
| 1.0 | 2024-11-18 | First issue: triggers and manual containment. |

## 1 Purpose and triggers

This runbook is for Fraud Operations and L2 or L3 staff who answer a suspected account takeover (ATO): a person other than the Customer controls the Customer's login, device, mobile number or credentials. Start it on **any one** of these triggers:

| Trigger | Where it appears |
|---|---|
| SIM swap or mobile-number change at the telecom operator, reported by the Customer or flagged by a risk feed | Fraud Analytics alert; Customer call |
| New device **plus** a new Beneficiary added **plus** a large transfer, in one session | `velocity` or ATO rule in the Transaction review queue |
| Password or PIN reset from a geography the Customer has never used | Authentication log |
| Customer reports an unknown debit and says their phone lost service or OTPs arrived late | L1 support |

## 2 Scope

It applies to `savings_regular`, `savings_salary`, `current` and BSBD accounts and to debit cards. Failed transactions without fraud are in RSK-SOP-003. The wider fraud policy is RSK-POL-001. Mule-account holds are in RSK-PBK-004.

## 3 Definitions

| Term | Meaning |
|---|---|
| Cooling period | The window after a Beneficiary is added during which transfers to it are capped; the Beneficiary is `pending_cooling` |
| Block (card) | A card status `blocked` or `temp_blocked`; a different thing from a Hold or a Freeze on an Account |
| Report time | The timestamp on the Customer's first report, recorded as the complaint timestamp |
| Fraud Operations lead | The senior Fraud Operations specialist on shift, accountable for the checklist |
| Working day | In the liability and shadow-credit counts, the RBI's own method: the home branch's schedule (RSK-SOP-002 5.3). Everywhere else, as defined in CORP-GDL-006 |

## 4 Roles

| Role | Responsibility |
|---|---|
| L1 support | Take the report, record the complaint number and timestamp, hand over at once |
| L2 fraud specialist | Run the containment steps; confirm each in LedgerLens |
| Head of Fraud Operations | Owns the runbook; decides recovery path; informs the Chief Information Security Officer on intrusion |
| Head of Disputes | Liability decision under RSK-SOP-002 |
| Chief Information Security Officer | CERT-In and RBI reporting under RSK-SOP-007 where a systems intrusion is suspected |

## 5 Steps with times

Times run from the report time (or the alert time, if Kosha's own alert came first). Clock targets are Kosha's own; the regulatory obligations are marked.

| Step | Action | Target | Obligation |
|---|---|---|---|
| 1 | Record the complaint number and timestamp; confirm who is calling by a call-back to the number on record before the SIM-swap date | 0 to 5 min | The Directions require the complaint number and timestamp on the acknowledgement |
| 2 | **Contain channels:** log out all sessions, unbind every device, disable UPI and net-banking login, stop OTPs to the new number | by 10 min | Act at once to stop further unauthorised transactions |
| 3 | **Block cards** through CS-SOP-004 and send the confirmation at once | by 10 min | Block on being informed; confirm immediately |
| 4 | **Beneficiaries:** set every Beneficiary added in the last 72 hours to `disabled`; confirm no cooling-period transfer is pending | by 15 min | None; Kosha control |
| 5 | **Pending Transactions:** recall or hold UPI or IMPS payments still in `pending` or `credit_delayed`; list the beneficiary accounts | by 20 min | None |
| 6 | **Contact the Customer** on a verified channel (see 6.1) and explain what has been stopped | by 30 min | Customer is told to report on 1930 or NCRP |
| 7 | Preserve evidence: authentication logs, device IDs, IP, SIM-change feed, Beneficiary audit trail | by 60 min | Keep as audit trail |
| 8 | Open the Dispute (reason `unauthorised`) and decide shadow credit under RSK-SOP-002 | by 4 h | Shadow credit within 10 working days of notification |
| 9 | If an intrusion into Kosha's systems is suspected, tell the Chief Information Security Officer | at once | CERT-In: 6 hours from noticing or being brought to notice; RBI as RSK-SOP-007 directs |
| 10 | Send the beneficiary-bank list to the Partner Bank's fraud desk to recall funds | by 4 h | Customer's own report on 1930 or NCRP is separate |

## 6 Customer contact, recovery and reporting

### 6.1 Customer contact

1. Call the number the Customer used **before** the takeover (from history), not the new one. Send an in-app message only if the device is not the compromised one.
2. Tell the Customer what is stopped, what is not (money already gone), and how to report on 1930 and the National Cybercrime Reporting Portal.
3. Never ask for an OTP, PIN or full card number.

### 6.2 Recovery and re-verification

1. Reinstate access only after identity is re-verified by V-CIP or in person. For an account opened with Aadhaar OTP e-KYC, remember it may not be operated beyond one year without completing full due diligence.
2. Register the new mobile number only after V-CIP. Until then, alerts go to the number on record before the takeover, or for OTP e-KYC accounts to the Aadhaar-registered number.
3. Re-enable Beneficiaries one by one, each through its Cooling period.

### 6.3 Liability and recovery of money

1. The Head of Disputes decides under RSK-SOP-002: for a Transaction up to 31 December 2026, zero liability if the Customer reports within 3 working days of the bank's communication, limited to the Table 1 cap for days 4 to 7, then Board policy. From 1 January 2027 the zero-liability window is 5 calendar days of the occurrence, and the small-value compensation scheme (85% of net loss, up to ₹25,000, for gross losses up to ₹50,000) can apply if the Customer has reported to both the bank and NCRP or 1930 within 5 days.
2. If the bank sent no SMS alert, that is bank deficiency: zero liability whether or not the Customer reports.
3. If the Customer shared an OTP or PIN, that is customer negligence: the Customer bears the loss until the report and the bank bears loss after it.
4. A takeover of a system in a third party (payment gateway, telecom provider) is a third-party breach; zero liability depends on timely reporting.

### 6.4 Regulatory reporting

Report an ATO that reflects a systems intrusion under RSK-SOP-007 (CERT-In Annexure I covers identity theft, spoofing and phishing, unauthorised access to accounts, and attacks on digital payment systems). Classify the fraud under RSK-POL-001 and file the FMR within 14 days of classification.

## 7 Exceptions and edge cases

1. **The Customer cannot be reached.** Keep channels and cards blocked. Retry the call at 15 minutes, 1 hour and 4 hours, then each morning for 3 days. Leave an SMS and an email without detail. Keep the Beneficiary and card blocks until the Customer is reached and re-verified; blocked channels are a protective step and not a finding. Record each attempt.
2. **The fraudster changed the registered mobile number.** Do not use the new number for contact or OTP. Use the previous number from history and the email on record; if both fail, require V-CIP or a branch visit. For OTP e-KYC accounts, alerts continue to the Aadhaar-registered mobile.
3. **Customer shared the OTP after a phishing link.** Negligence: the Customer bears the loss before the report; after it, the bank bears everything.
4. **Alert not sent by the bank.** Bank deficiency: zero liability whether or not reported.
5. **Loss ₹70,000 from 1 January 2027.** Above the ₹50,000 gross-loss limit, so no small-value compensation; only the liability rules apply.
6. **Reported to the bank but not on NCRP or 1930.** The compensation scheme needs both within 5 calendar days.

## 8 Worked examples

**8.1 Working-day count after a SIM swap.** The bank's SMS alert for an unauthorised ₹18,000 debit is received at 02:10 on Saturday 5 December 2026. Liability days are counted the RBI's way, by the home branch's schedule, and this branch works Monday to Friday. The date of receipt is excluded, so day 1 is Monday 7 December and day 3 is Wednesday 9 December. A report on Wednesday 9 December is within 3 working days (zero liability for a third-party breach). A report on Thursday 10 December is day 4: liability is the lower of the ₹18,000 transaction value and the Table 1 cap, so **₹10,000** on an ordinary savings account.

**8.2 Before and after the report.** A Customer who shared an OTP loses ₹20,000 at 21:05 and ₹12,000 at 21:55. The Customer reports at 21:40. The ₹20,000 before the report is the Customer's loss; the ₹12,000 after the report is the bank's. Total loss is ₹32,000: Customer ₹20,000, bank ₹12,000.

**8.3 The 2027 scheme.** On 14 January 2027 a caller deceives a Customer into approving two payments of ₹32,000 in all, and the Customer shares an OTP. This is not a third-party breach and not a bank fault, so the Customer would otherwise bear the loss made before the report. The Customer reports to the bank and on 1930 on 16 January, within 5 calendar days, and ₹2,000 is recovered. Net loss is ₹30,000; 85% = ₹25,500; the cap is ₹25,000, so the compensation is **₹25,000**. The same case with no 1930 report gets nothing from the scheme.

**8.4 Timed checklist.** A report arrives at 22:40. Channels and cards are contained by 22:50; Beneficiaries disabled by 22:55; Customer contacted by 23:10; evidence preserved by 23:40; Dispute open by 02:40 the next day. If the cause is suspected to be an intrusion, the 6-hour CERT-In clock runs from the time Kosha noticed or was brought to notice, for example 22:40, so it ends at 04:40; the RBI report follows RSK-SOP-007.

## 9 Related documents

- RSK-SOP-002 Disputes and Chargebacks SOP
- RSK-POL-001 Fraud Risk Management Policy
- RSK-SOP-007 CERT-In and RBI Cyber Incident Reporting SOP
- RSK-PBK-004 Mule Account Detection Playbook
- CS-SOP-004 Card Block and Unblock SOP
- ONB-SOP-002 Video-KYC (V-CIP) Procedure
- ENG-RBK-008 Incident Management Runbook and SEV Levels
