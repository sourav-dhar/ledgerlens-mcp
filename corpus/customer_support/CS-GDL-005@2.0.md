# Complaint Categorisation Guide

| Document control | |
|---|---|
| Document code | CS-GDL-005 |
| Version | 2.0 |
| Status | Effective |
| Effective date | 2026-07-01 |
| Review due | 2027-07-01 |
| Department | Customer support |
| Document type | Guideline |
| Owner | Head of Customer Experience |
| Approver | Principal Nodal Officer |
| Classification | Internal |
| Regulatory references | Reserve Bank – Integrated Ombudsman Scheme, 2026 (in force 1 July 2026), Annex Part B (complaint categories), cl.10(2), cl.12(2)(a); Commercial Banks – Internal Ombudsman Directions, 2026 (14 January 2026), cl.14(5); RBI Harmonisation of TAT and customer compensation for failed transactions using authorised Payment Systems (20 September 2019); Reserve Bank of India (Commercial Banks – Credit Cards and Debit Cards: Issuance and Conduct) Directions, 2025, paras 19, 25; Framework for compensation to customers for delayed updation/rectification of credit information (RBI/2023-24/72, 26 October 2023); Settlement of Claims in respect of Deceased Customers of Banks Directions, 2025 |
| Tags | complaints, categories, root-cause, query-vs-complaint, rbi-categories, disclosures |

> Kosha Financial and Nilgiri Bank are fictional. The regulations cited are real; nothing here is legal or compliance advice.

## Revision history

| Version | Date | Summary |
|---|---|---|
| 2.0 | 2026-07-01 | Aligned to the RB-IOS 2026 complaint form; added root-cause tags and the law-enforcement freeze rule. |
| 1.1 | 2025-02-10 | Added the two-issue rule. |
| 1.0 | 2024-05-06 | First issue. |

## 1 Purpose

This guideline gives every complaint at Kosha Financial Services Private Limited ("Kosha") one category, the right clock and a root-cause tag, so that complaints are counted in the same way as the RBI's complaint categories and reach the right owner. It also separates a query from a complaint and a Dispute from a complaint.

## 2 Scope

It applies to every written or spoken expression of dissatisfaction received by Kosha support, the Nodal Officers or the Principal Nodal Officer. It covers Deposit accounts, cards, UPI and other Rails and distributed loans of Nilgiri Bank Limited ("the Partner Bank").

## 3 Query, complaint and Dispute

### 3.1 The test

A **query** asks for information or a service and expresses no dissatisfaction ("What is the charge for an extra cheque book?"). A **complaint** expresses dissatisfaction with Kosha or the Partner Bank and asks, or can be taken to ask, for a remedy. A query that turns into dissatisfaction ("I was told ₹0 and was charged ₹118") becomes a complaint from that moment, and its day 0 is that contact.

### 3.2 Dispute versus complaint

A Dispute is a Customer's formal challenge to one Transaction, tracked to resolution within its TAT, with a reason from the set `unauthorised`, `goods_not_received`, `duplicate`, `amount_mismatch`, `failed_but_debited`, `credit_not_received`. A complaint is broader. A single contact may create both: the Dispute (`dsp_`) is the Transaction record, and the complaint is the Customer's relationship record. They carry the same category but different clocks.

### 3.3 Fraud is always a complaint

Every report of fraud or an unauthorised electronic transaction is registered as a complaint with a number and timestamp, whatever words the Customer uses. A "suggestion" or a "feedback" that the RBI would not accept as a valid complaint may be closed as a query; a fraud report never is.

## 4 Category tree

The Kosha category maps to one RBI complaint-form category. The clock owner is the rule that fixes the deadline.

| Code | Kosha category | Sub-categories | RBI category | Clock owner |
|---|---|---|---|---|
| D | Digital transactions | `D1` unauthorised or fraudulent; `D2` failed, debited but not credited; `D3` wrong beneficiary; `D4` mandate and NACH | Internet / Mobile / Electronic banking | D1: liability rules of RSK-SOP-002; D2: TAT of RSK-SOP-003 |
| C | ATM and cards | `C1` ATM cash not dispensed; `C2` card blocked or not delivered; `C3` card charges; `C4` card closure | ATM / Debit cards | C1: T+5; C2: CS-SOP-004 |
| K | KYC including freezing | `K1` re-KYC; `K2` KYC-driven restriction; `K3` freeze, lien or hold by law-enforcement order; `K4` PAN or Aadhaar linking | KYC updation (including freezing of accounts) | K2: ONB-SOP-004; K3: LGL-SOP-005 |
| F | Charges | `F1` fee charged; `F2` charge not notified; `F3` minimum-balance charge | The category of the product charged | SLS-POL-001; 30 days' notice |
| M | Mis-selling | `M1` wrong product; `M2` misleading offer | Mis-selling | SLS-POL-004 |
| A | Deposit accounts | `A1` opening; `A2` operation; `A3` inoperative; `A4` deceased claim; `A5` nomination | Deposit account (saving and current) including opening/operation | A4: CS-SOP-006 |
| L | Digital lending | `L1` loan terms; `L2` recovery conduct | Loans and advances | Digital Lending Directions: separate nodal officers |
| S | Staff conduct | `S1` rude; `S2` outsourced agent | Staff behaviour | CS-PBK-001 |
| P | Data and privacy | `P1` access or correction; `P2` consent | No RBI category: handled by the Data Protection Officer | LGL-POL-002 |

A complaint about credit information held by a credit information company follows the framework of 26 October 2023: the lender has 21 days to send corrected data and the company has the rest of 30 days in all, with ₹100 for each calendar day of delay after that.

## 5 Root-cause tags

Each closed complaint carries exactly one primary tag and may carry a second:

| Tag | Use when |
|---|---|
| `system_failure` | A Kosha or Partner Bank system fault caused it |
| `process_gap` | The process or SOP did not cover the case |
| `third_party` | A Rail, merchant, beneficiary bank or vendor caused it |
| `partner_bank` | A Partner Bank decision caused it |
| `customer_awareness` | The Customer misunderstood a rule that was disclosed |
| `fraud_social_engineering` | A scam, phishing or credential sharing caused it |
| `staff_conduct` | An agent's behaviour caused it |
| `regulatory_requirement` | A law or order required the action |

## 6 Procedure

1. Read the Customer's words, not the topic of the thread.
2. Decide: query or complaint (3.1). Register complaints.
3. Pick the category and sub-category that matches the **primary** loss to the Customer.
4. If there is a second issue with its own clock, open a second record and link both (section 7, example 1).
5. Set the clock from the category (section 4). The written reply is due within 30 days of receipt in every category; shorter clocks apply on top.
6. Tag the root cause at closure, not at registration.
7. If the complaint is wholly or partly rejected, send it for Internal Ombudsman review (CS-GDL-002).

## 7 Worked examples and edge cases

**Example 1: two issues in one complaint.** On Monday 2 November 2026 a Customer writes that a UPI transfer of ₹4,000 was debited and never credited, and that the agent who took the call was rude. Two records: D2 (failed transaction, due back by T+1, ₹100 a day after) and S1 (staff conduct). Each has its own owner and root cause, and both answer within 30 days. The failed-transaction record is the one with the shorter clock.

**Example 2: a query that becomes a complaint.** A Customer asks the cost of an extra cheque book (query). Told ₹0, she later finds ₹118 debited and calls to complain. The complaint is F2 (charge not notified), with day 0 on the day she called, not on the day of the original query. If the Schedule of Charges required 30 days' notice and none was given, the charge is reversed.

**Example 3: a law-enforcement freeze.** A Customer complains that ₹40,000 is held, on an order, although the balance is ₹6 lakh. Category K3. Ask LedgerLens for the hold amount, send the Customer's grievance on the route in LGL-SOP-005, and tag `regulatory_requirement`. Tell the Customer the Ombudsman does not take up action complying with a law-enforcement order, but that a delay in Kosha's service in telling him about it can be complained about; open a separate service record if there was one.

**Example 4: a complaint that should not be an Ombudsman matter.** A vendor writes about an unpaid invoice. It is a vendor dispute, outside the RBI scheme; close it as a query and send it to the vendor owner.

**Example 5: internal administration.** A staff member's HR grievance mistakenly sent to support is excluded from Internal Ombudsman review (internal administration and HR); redirect it to the Chief People Officer's team.

## 8 Disclosures

Category and root-cause counts feed three outputs: the quarterly report to the Customer Service Committee; the quarterly Internal Ombudsman report that the Partner Bank files with the RBI by the 15th of the month after each quarter; and the complaint statistics the Partner Bank discloses. An uncategorised or miscategorised complaint distorts all three, so L2 checks the category before closure.

## 9 Related documents

CS-PBK-001 Support Tiering Playbook; CS-GDL-002 Escalation Matrix; CS-GDL-007 Frozen Account Communication Guide; CS-SOP-006 Deceased Claim Settlement SOP; LGL-POL-004 Grievance Redressal Policy; LGL-SOP-005 Law-Enforcement Request and Account Freeze SOP; RSK-SOP-002 Disputes and Chargebacks SOP; RSK-SOP-003 Failed-Transaction TAT and Compensation SOP; ONB-SOP-004 Periodic Re-KYC SOP.
