# Frozen Account Communication Guide

| Document control | |
|---|---|
| Document code | CS-GDL-007 |
| Version | 1.4 |
| Status | Effective |
| Effective date | 2025-09-15 |
| Review due | 2026-09-15 |
| Department | Customer support |
| Document type | Guideline |
| Owner | Head of Customer Experience |
| Approver | General Counsel |
| Classification | Internal |
| Regulatory references | Prevention of Money-laundering Act, 2002, s.12 (reporting entities and confidentiality of information furnished to FIU-IND); FIU-IND circular of 2 June 2025 (informing an Account holder of the law-enforcement agency's contact details is not tipping off); Master Direction – Know Your Customer (KYC) Direction, 2016, as amended (temporary cessation of operations only after notice and a reasonable opportunity to be heard; relaxations for illness and old age; periodic updation every 2, 8 and 10 years for high, medium and low risk Customers); Order dated 2 February 2021 under s.51A of the Unlawful Activities (Prevention) Act, 1967 (freezing of funds; unfreezing applications forwarded to the Central Nodal Officer within 2 working days) |
| Tags | frozen-account, no-tipping-off, lien, re-kyc, sanctions, scripts, frozen-salary |

> Kosha Financial and Nilgiri Bank are fictional. The regulations cited are real; nothing here is legal or compliance advice.

## Revision history

| Version | Date | Summary |
|---|---|---|
| 1.4 | 2025-09-15 | Added the frozen-salary-account script and the rule never to confirm or deny a report; agency contact rule from the FIU-IND circular of 2 June 2025. |
| 1.3 | 2025-03-10 | Re-KYC partial restriction script added. |
| 1.0 | 2023-08-14 | First issue. |

## 1 Purpose

This guideline tells support staff of Kosha Financial Services Private Limited ("Kosha") what they may and may not say to a Customer whose Account is frozen, held or restricted, for each cause of the restriction. It protects the Customer's right to a clear and courteous answer and protects Kosha from tipping off.

## 2 Scope

It applies to L1 and L2 agents on chat, phone and email. It covers four causes: a law-enforcement lien, hold or seizure; a restriction for re-KYC; a government order under which funds are frozen; and an internal fraud hold. Kosha's decisions on whether to restrict an Account are made elsewhere (LGL-SOP-005, CMP-SOP-005, RSK-PBK-004); this guideline covers only the conversation. Nilgiri Bank Limited ("the Partner Bank") is the bank of record; the RBI's directions reach Kosha through the outsourcing agreement.

## 3 The governing rule: never tip off

Kosha reports suspicious activity to FIU-IND under the Prevention of Money-laundering Act, 2002 through the Partner Bank's Principal Officer, who is the officer on record with FIU-IND and files the report; Kosha's Financial Crime Operations prepares it. A Customer must never learn that a report was or was not filed, that Kosha has screened or reviewed the Customer, or that an investigation exists.

### 3.1 What may never be said or written

| Never say | Reason |
|---|---|
| "A suspicious transaction report was filed" or "none was filed" | Confirming or denying is tipping off; a false denial is also improper |
| "You are under investigation" or "under review" | Reveals the status `under_investigation` |
| "A screening or name match caused this" | Reveals screening (CMP-SOP-005) |
| "Our compliance team saw an alert" | Reveals the monitoring outcome |
| "Do not worry, this will be lifted soon" | A promise Kosha cannot keep |
| Any prediction of a release date | Not Kosha's to give |

### 3.2 What may be said

- "I am not able to discuss the reasons for a restriction on an Account."
- "You can raise a grievance. I am registering it now and giving you complaint number {{complaint_number}}."
- The contact details of a law-enforcement agency, when the restriction is a law-enforcement hold and the contact is on file.

## 4 Find the cause first

Read the restriction in LedgerLens. The field that a support role can see is the type of restriction, not the reason.

| Cause | Customer status or marker | May say | Owner |
|---|---|---|---|
| Law-enforcement lien, hold or seizure | `active` with a lien marker; `frozen` where channels are suspended | The amount held, the agency's name and contact, the grievance route | Financial Crime Operations; LGL-SOP-005 |
| Re-KYC partial restriction | `on_hold` with a KYC marker | That KYC is due and how to update it | KYC Operations; ONB-SOP-004 |
| Government order freezing funds | `frozen` | Nothing about the reason | Chief Compliance Officer |
| Internal fraud hold | `on_hold` with a fraud marker | That a temporary hold exists for security and that a specialist will contact the Customer | Fraud Operations |

## 5 Scripts

### 5.1 Law-enforcement hold

1. Say what is held: "₹40,000 is held on an order from the agency named in your notice."
2. Say what is free: the balance outside the hold stays usable unless the order says otherwise.
3. Give the agency's name and contact. Giving these is not tipping off (FIU-IND circular of 2 June 2025). Never give the complainant's details.
4. Do not discuss the case.
5. Explain that the Customer can raise a grievance; Legal sets the route (LGL-SOP-005), and no clock is quoted from memory.
6. The Ombudsman does not take up action in compliance with a law-enforcement order; a delay by Kosha in telling the Customer can be complained about.

### 5.2 Re-KYC restriction

Tell the Customer the KYC date and how to update it in the app or by video. A Customer may be restricted only after notice and a reasonable opportunity to be heard; if the Customer says no notice was received, record it and tell L2. Relaxations exist for illness and old age; for example, a Customer in hospital who cannot give PAN or Form 60 is referred to L2 for the relaxation. Periodic updation is due every 2 years for high-risk, 8 years for medium-risk and 10 years for low-risk Customers.

### 5.3 Government order

Say only: "I am not able to discuss the reason." An application to unfreeze funds goes to Compliance, which forwards it to the Central Nodal Officer within 2 working days. L1 does not explain the order.

### 5.4 Internal fraud hold

Use the protective-hold macro in CS-TPL-003. Do not explain the cause. A specialist contacts the Customer on the registered number.

## 6 Tone and escalation

Be calm, brief and respectful. Apologise for the inconvenience, not for the decision. Never argue and never speculate. If the Customer is distressed or vulnerable, follow CS-PBK-001. If the Customer threatens to go to the press or to the RBI, say that is the Customer's right, give 14448 and the RBI portal, and tell L2 (CS-GDL-002).

## 7 Worked examples

**Example 1: frozen salary account and rent due.** A salary Customer has ₹1,25,000 and a law-enforcement hold of ₹40,000. Rent of ₹32,000 is due on the 5th. Available balance is ₹1,25,000 less ₹40,000, which is ₹85,000, so the rent can be paid. Tell the Customer both numbers: ₹40,000 held, ₹85,000 free.

**Example 2: rent due and a total freeze.** A Customer's whole Account is frozen and ₹28,000 of rent is due on Wednesday 1 October 2025. L1 cannot lift or explain the freeze. L1 apologises, sends the neutral restriction macro in CS-TPL-003, registers a complaint, and asks the L2 queue for a priority call. L1 never suggests opening another account or moving funds.

**Example 3: "Did you file an STR on me?"** The Customer asks directly. The agent says: "I am not able to discuss the reasons for a restriction on an Account. I can register a grievance." The agent never answers yes or no, and never says "you have nothing to worry about".

**Example 4: a Customer who cannot give PAN.** A Customer of 82 in hospital cannot provide a PAN or Form 60 before the date notified. L1 does not restrict the Account further; L2 applies the relaxation for illness and old age.

**Example 5: "Which police station?"** The Customer says the notice named no station. The agent reads the agency name and address on file, and gives no detail of the person who complained.

**Example 6: the complainant calls.** A fraud victim asks whether the beneficiary's Account has been held. The agent says nothing about any Account except the caller's own.

## 8 Related documents

CS-PBK-001 Support Tiering Playbook; CS-GDL-002 Escalation Matrix; CS-TPL-003 Response Macros Library; LGL-SOP-005 Law-Enforcement Request and Account Freeze SOP; CMP-POL-001 Anti-Money Laundering and Countering the Financing of Terrorism Policy; CMP-SOP-003 STR and CTR Filing to FIU-IND SOP; CMP-SOP-005 Sanctions and PEP Screening SOP; ONB-SOP-004 Periodic Re-KYC SOP; RSK-PBK-004 Mule Account Detection Playbook.

## 9 Regulatory references

See the front matter. Clocks for law-enforcement holds and internal fraud holds sit in the documents named in section 8 and are not repeated here.
