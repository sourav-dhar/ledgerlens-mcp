---
doc_code: RSK-POL-001
version: "1.0"
review_due: 2026-09-02
regulatory_refs:
  - "Master Directions on Fraud Risk Management (RBI/DOS/2024-25/118, DOS.CO.FMG.SEC.No.5/23.04.001/2024-25, 15 July 2024), cl. 2.1.1.2, 3.3.4, 3.4.2, 4.1.3, 4.1.5, 6.2.2, 6.3.1, 6.4.2, 8.4.2, 9.1"
  - "RBI circular on Customer Protection – Limiting Liability of Customers in Unauthorised Electronic Banking Transactions (RBI/2017-18/15, DBR.No.Leg.BC.78/09.07.005/2017-18, 6 July 2017)"
tags: [fraud, fmr, natural-justice, early-warning-signals, red-flagged-account, scbmf]
revision_history:
  - { version: "1.0", date: 2024-09-02, summary: "First issue under the Master Directions on Fraud Risk Management of 15 July 2024." }
---

## 1 Purpose

This Policy sets how Kosha Financial Services Private Limited ("Kosha") prevents, detects, classifies and reports fraud on the accounts, cards and payment rails it operates for Nilgiri Bank Limited (the "Partner Bank"). It implements, through the outsourcing agreement, the Master Directions on Fraud Risk Management of 15 July 2024 that bind the Partner Bank.

## 2 Scope

The Policy covers fraud against the Partner Bank or its Customers that is detected on a Kosha-operated product: electronic banking and digital payment fraud, card fraud, account takeover, mule accounts, loan-application fraud on loans Kosha distributes, and fraud by or at a vendor or a staff member. Customer losses and liability are decided under RSK-SOP-002; the failed-transaction rules sit in RSK-SOP-003. The Policy is not a substitute for those documents.

## 3 Definitions

| Term | Meaning in this Policy |
|---|---|
| FMR | Fraud Monitoring Return filed with the Reserve Bank of India ("RBI") through the Partner Bank |
| Classification | The reasoned decision that an event is a fraud, taken after the process in section 4.3 |
| SCBMF | Special Committee of the Board for Monitoring Frauds, a committee of the Partner Bank's board |
| EWS | Early Warning Signal: an indicator that an account or relationship may be turning fraudulent |
| Red-flagged account | An account in which EWS alerts have been examined and a fraud suspicion recorded, pending classification or de-flagging |
| LEA | Law-enforcement agency: State or Union Territory Police, SFIO or CBI as the table in section 4.5 directs |

## 4 Policy statements

### 4.1 Principles

1. Fraud risk is managed on three lines: Fraud Operations and Fraud Analytics detect, the Chief Risk Officer oversees, Internal Audit tests.
2. Monitoring of transactions runs in real time or with the minimum time lag, with special vigilance on accounts that are not KYC-compliant and on `mule_account` typology hits.
3. No Customer is classified as fraudulent without the process in section 4.3.
4. A report to a regulator or LEA is made from facts known; it is not delayed to complete an investigation.

### 4.2 Fraud classification

An event is classified by Fraud Operations, approved by the Chief Risk Officer and notified to the Partner Bank's fraud monitoring function. Fraud categories follow the FMR categories, including "fraudulent electronic banking and digital payment related transactions committed on banks". Payment-system disputed, suspected or attempted frauds are also reported to RBI's Central Payments Fraud Information Registry (CPFIR); where the event is concluded to be a fraud on the bank, it also goes in an FMR. The reported date of detection is the date the fraud came to light, not the date of approval of the classification (cl. 8.4.2).

### 4.3 Natural justice before classification

Before a person or entity is classified as having committed fraud where civil consequences follow (for example debarment from new credit or listing for caution), Kosha shall:

1. issue a detailed show-cause notice (SCN) with full details of the transactions or events relied on;
2. allow **at least 21 days** from the SCN for a reply;
3. consider the reply, and pass a reasoned order stating the facts, the submissions made and the reasons for the decision.

A notice allowing fewer than 21 days, or an order that does not address the reply, is non-compliant and the classification shall be set aside and redone. Persons or entities classified as fraud are debarred for **5 years** from raising funds or new credit from RBI-regulated entities, counted from full repayment or settlement.

### 4.4 Early warning signals and red-flagging

1. EWS are integrated with the core banking system. The Risk Management Committee of Kosha's Board approves the EWS indicator set that the Partner Bank adopts.
2. An EWS alert is examined within a TAT that is preferably not more than **30 days** (cl. 3.4.2).
3. An account with aggregate exposure of **₹3 crore or more** that is red-flagged is reported on CRILC within **7 days** (cl. 3.3.4, 4.1.3). An account below that figure is red-flagged in Kosha's systems but needs no CRILC report.
4. Classification as fraud, or de-flagging, is ordinarily completed within **180 days** of red-flagging (cl. 4.1.5); beyond that the case goes to the SCBMF and supervisory review.
5. An account under suo motu LEA investigation is red-flagged immediately.

### 4.5 Reporting to law enforcement and RBI

| Fraud amount (private-sector bank) | Report to |
|---|---|
| Below ₹1 crore | State or Union Territory Police |
| ₹1 crore and above | State or Union Territory Police and SFIO, in the FMR format |

(Public-sector banks report to State Police below ₹6 crore and to CBI from ₹6 crore; the Partner Bank is a private-sector bank, so the CBI limb does not apply to Kosha.)

1. Reports to LEA are made immediately on classification or earlier on suspicion of an offence. This version sets no separate amount below which a fraud is not reported to LEA; Fraud Operations decides case by case and records the reason.
2. The Customer's own report on NCRP or 1930 is separate and does not discharge the bank's duty.
3. The FMR is due within **14 days** of classification, for any amount (cl. 6.3.1). Day 0 is the date of classification.
4. Theft, burglary, dacoity or robbery is reported to RBI immediately and not later than 7 days; a quarterly return follows within 15 days of the quarter end (cl. 9.1).
5. Closure of a case for statistical purposes is allowed up to **₹1 crore** where investigation or trial has stalled for more than 3 years from the FIR (cl. 6.4.2).

## 5 Governance

### 5.1 Board and committees

The Partner Bank's Board approves its Fraud Risk Management Policy and reviews it at least once in three years. Kosha's Board reviews this Policy every two years and on any change to the Master Directions. The SCBMF has at least 3 members, including a whole-time director and at least two independent or non-executive directors. Kosha's Risk Management Committee receives the same quarterly fraud report that the SCBMF receives.

### 5.2 Roles

| Role | Responsibility |
|---|---|
| Chief Risk Officer | Owns the Policy; approves classifications; reports to the Risk Management Committee |
| Head of Fraud Analytics | EWS rules, typology tuning, red-flag recommendations |
| Head of Fraud Operations | Investigations, SCNs, FMR preparation, LEA liaison |
| Head of Disputes | Customer liability decisions (RSK-SOP-002) |
| Chief Compliance Officer | Confirms regulatory clocks and cross-regulator reporting |
| Chief Information Security Officer | Cyber-related frauds, with reporting under RSK-SOP-007 |

## 6 Worked examples and edge cases

**6.1 FMR timing.** A card-not-present fraud on a Customer's debit card is classified on Tuesday 8 October 2024. The FMR is due by Tuesday 22 October 2024 (day 14). The ₹60,000 amount does not change this: an FMR is due irrespective of amount. The detection date reported is the date the Customer's complaint brought the fraud to light, for example 30 September 2024, even though approval came on 8 October.

**6.2 Law-enforcement routing.** A fraud of exactly ₹1,00,00,000 goes to State Police and SFIO. A fraud of ₹99,99,999 goes to State Police only. A ₹60,000 fraud is reported to LEA at the discretion of Fraud Operations under 4.5(1), but the FMR is due regardless.

**6.3 A show-cause notice that is too short.** An SCN served on 4 November 2024 gives a borrower 14 days. It is non-compliant: the reply period shall run at least to 25 November 2024, and an order passed before that is invalid. The fresh SCN restarts the 21 days.

**6.4 A red-flagged account below the CRILC line.** A red-flagged account has aggregate exposure of ₹2.5 crore. It is below ₹3 crore, so no CRILC report is required. The 180-day resolution norm still applies through this Policy: red-flagged on 1 October 2024, the account must be classified or de-flagged by 30 March 2025.

**6.5 Fraud discovered at a vendor.** A card-embossing vendor reports on a Friday that an employee skimmed card data. Fraud Operations notifies the Partner Bank's fraud monitoring function the same day. Classification as fraud on the bank follows the process in 4.3 if civil consequences for the vendor are intended; it is not delayed for that. The vendor's incident does not remove Kosha's own duty to report within the FMR clock.

**6.6 A Customer classified without a hearing.** An analyst marks a Customer "fraudulent" on a `mule_account` alert and the status is applied without notice. This is a breach of 4.3. The marking is withdrawn, the Customer's account is handled under RSK-PBK-004 instead, and the incident is recorded under RSK-SOP-006.

## 7 Breach

Failure to meet a clock or process in this Policy is reported to the Chief Risk Officer within one working day and to the Risk Management Committee at its next meeting. Staff accountability is time-bound and decided under the Code of Conduct (CORP-POL-002).

## 8 Review

Reviewed every two years, and earlier on a new RBI Direction. Next review due 2 September 2026.

## 9 Related documents

- RSK-SOP-002 Disputes and Chargebacks SOP
- RSK-SOP-003 Failed-Transaction TAT and Compensation SOP
- RSK-PBK-004 Mule Account Detection Playbook
- RSK-RBK-005 Account Takeover Response Runbook
- RSK-SOP-007 CERT-In and RBI Cyber Incident Reporting SOP
- CMP-SOP-003 STR and CTR Filing to FIU-IND SOP
- LGL-SOP-005 Law-Enforcement Request and Account Freeze SOP

## 10 Regulatory references

Master Directions on Fraud Risk Management, 15 July 2024: cl. 2.1.1.2 natural justice, 3.3.4 and 4.1.3 red-flagged accounts and CRILC, 3.4.2 EWS and monitoring, 4.1.5 180-day norm, 6.2.2 CPFIR, 6.3.1 FMR within 14 days, 6.4.2 closure for statistical purposes, 8.4.2 date of detection, 9.1 theft and burglary.
