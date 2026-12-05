---
doc_code: LGL-GDL-008
version: "1.0"
review_due: 2026-07-01
regulatory_refs:
  - "Reserve Bank of India (Digital Lending) Directions, 2025 (RBI/2025-26/36, DOR.STR.REC.19/21.07.001/2025-26, 8 May 2025), paras 6, 8-13, 16-28"
  - "Reserve Bank of India circular DOR.STR.REC.13/13.03.00/2024-25, 15 April 2024 (Key Fact Statement)"
  - "Reserve Bank of India circular DoR.MCS.REC.28/01.01.001/2023-24, 18 August 2023 (penal charges)"
  - "Reserve Bank of India Digital Lending Guidelines, 2 September 2022 (RBI/2022-23/111), superseded by the 2025 Directions"
tags: [digital-lending, lsp, kfs, cooling-off, dla, dlg, default-loss-guarantee, data-collection]
revision_history:
  - { version: "1.0", date: 2025-07-01, summary: "First issue under the Digital Lending Directions, 2025, which replaced the Digital Lending Guidelines of 2 September 2022." }
---

## 1 Purpose and scope

1.1 Kosha does not lend from its own balance sheet. It distributes loans of Nilgiri Bank Limited ("the Partner Bank") as a Lending Service Provider (LSP) through the Kosha app, which is a Digital Lending App (DLA). The Partner Bank is the regulated entity (RE). This note records what the Reserve Bank of India (Digital Lending) Directions, 2025 require of the Partner Bank and of Kosha as its LSP, and how Kosha complies.

1.2 The Directions are effective from 8 May 2025, with the exceptions in section 3. EMI programmes on credit cards are governed by the card Directions, not these.

## 2 Roles

| Party | Role | Duty |
|---|---|---|
| Nilgiri Bank Limited | Regulated entity | Lends, owns the loan, sets the cooling-off period, pays Kosha's fees |
| Kosha | LSP; operates the DLA | Sourcing, onboarding, servicing, no handling of loan funds |
| Chief Compliance Officer | Certifies DLA reporting | Signs the DLA report |
| Nodal grievance officers | One for the RE and one for the LSP | Handle loan complaints |

## 3 Requirements and how Kosha complies

### 3.1 Funds flow (para 9)

Disbursal goes only into the borrower's own bank account, with narrow exceptions: statutory mandates, co-lending, and end-use paid directly to the end beneficiary. Repayment goes directly to the RE's account; there is **no pass-through** account of an LSP or other third party. Fees of the LSP are paid by the RE and are **not charged to the borrower**. A cash recovery in a delinquent case is reflected in the books the same day.

### 3.2 Key Fact Statement and documents (paras 6, 8)

Before the borrower is bound, a Key Fact Statement (KFS) is given, in the form of the RBI circular of 15 April 2024, showing the annualised rate (APR), all charges (including any one-time processing fee) and the penal charges as the circular of 18 August 2023 requires. The digitally signed KFS, the sanction letter, statements and privacy policies are sent automatically to the borrower's registered email or SMS.

From **1 November 2025**, when an LSP shows offers from more than one lender, the digital view lists for each offer the lender's name, amount, tenor, APR, the monthly obligation, penal charges and a link to the KFS. Lenders whose offers did not match are named. The view must not use dark patterns.

### 3.3 Cooling-off period (para 10)

A borrower can exit by paying the principal and the proportionate APR **with no penalty**. The period is set by the RE's Board and may not be less than **1 day**. A reasonable one-time processing fee may be retained if it is disclosed in the KFS. The Partner Bank's Board has set **3 days** for loans distributed by Kosha. Day 0 is the day of disbursal; the last day of exit is the third calendar day after it, up to midnight.

### 3.4 Credit limits

Kosha does not raise a credit limit unless the borrower has given explicit consent, in line with the Directions' requirement of explicit, auditable consent (LGL-POL-006).

### 3.5 Data (paras 12-13)

- Data is collected only as needed, with prior explicit consent and an audit trail.
- No access to the phone's contacts, files, call logs or telephony. Camera, microphone and location only one time and when needed.
- No biometric data is stored by the LSP; the LSP keeps only the minimum.
- Data is stored only on **servers in India**. If it is processed abroad, it is deleted there and returned within **24 hours**.
- The privacy policy is disclosed (LGL-POL-002).

### 3.6 Grievance (para 11)

Both the RE and the LSP name a nodal grievance officer, shown on the website, in the app and in the KFS. If a complaint is rejected, the borrower is dissatisfied, or there is no reply in **30 days**, the borrower may go to the RBI's complaint management system portal (LGL-POL-004).

### 3.7 Reporting (paras 16-17)

All digital loans are reported to credit information companies, **whatever the tenor**. The DLA is reported on the RBI's CIMS portal, as required by **15 June 2025**, certified by the Chief Compliance Officer.

### 3.8 Default loss guarantee (paras 18-28)

If a DLG arrangement is ever proposed for Kosha-distributed loans, the following apply. The provider must be a company, under a Board policy; the form may be cash, a lien-marked fixed deposit with a scheduled bank, or a bank guarantee; the cap is **5% of the disbursed portfolio**; the guarantee is invoked within **120 days** overdue; its tenor is at least the longest loan tenor; the LSP discloses it monthly on its website within **7 working days** of month end; it is not for revolving digital credit or credit cards; and recognition of NPAs stays with the RE.

## 4 What changed from the 2022 Guidelines

| Item | Guidelines of 2 September 2022 | Directions of 8 May 2025 |
|---|---|---|
| Cooling-off | At least **3 days** for loans of 7 days or more; **1 day** for loans under 7 days | At least **1 day**, any tenor |
| Default loss guarantee | Dealt with under securitisation rules and a separate 2023 circular | Codified: 5% cap, 120 days, forms, disclosure |
| DLA register | Via the Sachet portal | Reported on CIMS from 15 June 2025 |
| Multi-lender view | None | From 1 November 2025 |

## 5 Worked examples and edge cases

**5.1 Exit on day 2.** A borrower takes ₹1,20,000 at an APR of 18% on Monday 1 December 2025 and exits on Wednesday 3 December, in the 3-day period. They owe the principal, plus interest for 2 days: ₹1,20,000 × 0.18 × 2 ÷ 365 = **₹118.36**, plus the processing fee of ₹1,200 only because it is in the KFS: **₹1,21,318.36**. No penalty. Had the KFS not shown the fee, it could not be retained.

**5.2 The last day.** A loan is disbursed on Wednesday 10 December 2025. With a 3-day period, exit is free until midnight on Saturday 13 December. An exit on Sunday 14 December is outside the period, and the loan's ordinary prepayment terms apply.

**5.3 LSP fee charged to the borrower.** A borrower finds a ₹500 "service fee" on the repayment schedule. It is charged by the LSP, which the Directions do not allow. Remove it, refund it with the next schedule, tell the Partner Bank, and record an incident in Operational Risk.

**5.4 Contact-list permission.** A feature asks for the contact list. This is not allowed (para 12(i)); the feature is withdrawn.

**5.5 No reply on day 31.** A borrower complained on 1 March and heard nothing by 1 April (day 31). The RBI portal is now open to the borrower. Staff must give them the portal's address.

**5.6 DLG at day 121.** A guarantee is invoked on day 121 of overdue. It is outside the 120-day window.

**5.7 Credit-card EMI.** A customer asks to cancel a card EMI conversion in the cooling-off period. The card Directions apply, not these.

**5.8 Foreign analytics.** Loan data is processed by a tool abroad at 10:00 on Monday. It must be deleted abroad and be back in India by 10:00 on Tuesday.

**5.9 Repayment via a pool account.** A borrower pays an EMI into an account owned by the LSP. It is not allowed. Refund it and direct the borrower to pay the RE's account.

## 6 Related documents

- LGL-POL-006 Customer Consent Management Policy; LGL-POL-004 Grievance Redressal Policy
- LGL-TPL-003 Data Processing Agreement Template
- SLS-POL-001 Product Catalogue and Schedule of Charges
