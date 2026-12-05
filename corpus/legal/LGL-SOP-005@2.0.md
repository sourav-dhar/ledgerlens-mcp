# Law-Enforcement Request and Account Freeze SOP

| Document control | |
|---|---|
| Document code | LGL-SOP-005 |
| Version | 2.0 |
| Status | Effective |
| Effective date | 2026-02-02 |
| Review due | 2027-02-02 |
| Department | Legal |
| Document type | SOP |
| Owner | General Counsel |
| Approver | Chief Compliance Officer |
| Classification | Restricted |
| Regulatory references | Ministry of Home Affairs / Indian Cyber Crime Coordination Centre (I4C), SOP for NCRP-CFCFRMS, Custody, Restoration of money and Grievance Redressal, 2 January 2026, paras 6.1, 9.1, 10, 11; Bharatiya Nagarik Suraksha Sanhita, 2023, ss.94, 106, 107, 168 (in force 1 July 2024); Prevention of Money-laundering Act, 2002, s.12AA; FIU-IND circular of 2 June 2025 on tipping off, as cited in the MHA/I4C SOP, para 9.1(ii); Reserve Bank – Integrated Ombudsman Scheme, 2021, cl.10(2) |
| Tags | law-enforcement, freeze, lien, ncrp, cfcfrms, 1930, bnss, grievance, tipping-off |

## Revision history

| Version | Date | Summary |
|---|---|---|
| 2.0 | 2026-02-02 | Rebuilt around the MHA/I4C SOP of 2 January 2026: hold only the disputed amount, 7-day submission of customer grievances, review timelines, lapse at 90 days. |
| 1.3 | 2024-07-01 | Re-cited from the Code of Criminal Procedure to the Bharatiya Nagarik Suraksha Sanhita. |

> Kosha Financial and Nilgiri Bank are fictional. The regulations cited are real; nothing here is legal or compliance advice.

## 1 Purpose

This SOP tells staff how to verify and act on requests from law-enforcement agencies (LEAs) and courts to hold, freeze or seize money in accounts of Kosha's Customers, and how to deal with the Customer's grievance. It follows the Ministry of Home Affairs (MHA) and I4C SOP of 2 January 2026 for the National Cybercrime Reporting Portal (NCRP) and its Citizen Financial Cyber Fraud Reporting and Management System (CFCFRMS). The principle is simple: **hold only the amount in dispute**, record everything, and never act on an unverified instruction.

## 2 Scope and terms

2.1 It covers requests that reach the Partner Bank or Kosha by the NCRP and the helpline **1930**, police notices, and court orders. It does not cover holds that Kosha places on its own initiative.

2.2 Terms follow GLOSSARY. A **Hold** is an amount earmarked pending an outcome; a **Lien** is a legally enforceable claim marked on a balance; a **Freeze** is a restriction on an Account (debit, credit or total). The MHA SOP uses "hold" for what Kosha records in the ledger as a Lien with the order reference. A Lien on part of a balance leaves the Customer `active`; suspending channels sets the Customer to `frozen`.

2.3 **Roles.** The Partner Bank's nodal officer enters and removes holds on CFCFRMS; Kosha's Financial Crime Operations applies them in the ledger within the same working shift. The Legal desk, under the General Counsel, verifies non-portal requests. The Head of Customer Service Operations owns customer communication under CS-GDL-007.

## 3 Request channels and legal basis

| Channel | Legal basis | Action |
|---|---|---|
| NCRP complaint or call to 1930, notified through CFCFRMS | Notice under **s.168 read with s.94 BNSS** to all banks | Hold the **reported amount** in real time |
| Police order to seize or suspend digital banking | **s.106 BNSS** (formerly s.102 CrPC), only against an FIR or e-FIR, a copy accompanying the order | Act on the order's terms after verification |
| Court order | Order of the court | Legal desk reads it; act as it directs |
| Attachment or forfeiture of proceeds of crime | **s.107 BNSS**, which needs a Magistrate's order | Never act on a police letter alone |

3.1 Under s.106(3) BNSS a police officer must report a seizure to the Magistrate **forthwith**. If the order says it has been or will be reported, note the order reference; if the order does not mention it, record the omission and ask the Legal desk.

## 4 Verifying a request

4.1 Before any action, check: the issuing authority is competent; the order or notice names the account, the amount and the FIR or complaint number; a copy of the FIR or e-FIR is attached for s.106; the signature and date are present.

4.2 A request that arrives only by **email from an address you cannot confirm** is not an order. Do not act on it and do not reply with Customer information. The Legal desk confirms the sender's domain is an official government or police domain and calls back on a number taken from an official directory, **never** the number in the email. NCRP notices arrive on the portal; an emailed screenshot is not one. Once verified, the request is treated as received at the time of verification.

4.3 If the order is facially valid and from the competent authority, comply even where you think the amount is high; record your concern for the Legal desk. If it is invalid on its face, refuse and say why in writing.

4.4 Log the request with its date and time (IST) before acting.

## 5 The cyber-fraud hold process

5.1 **Hold the reported amount only.** Put a lien for the amount reported by the victim, not the whole balance.

5.2 **Reported multiple times.** If the account has been reported more than once, suspend RTGS, NEFT, IMPS, UPI, AePS, ATM, PPI and card transactions, leaving branch transactions open, or seize the funds as the order directs. Then run Enhanced Due Diligence (EDD) under PMLA s.12AA (CMP-SOP-004).

5.3 **Balance less than the amount.** Hold what is there and mark a hold on the account so that later credits can be held up to the reported amount. This applies to **first-layer accounts only**, not nodal, pool or escrow accounts. Do not send an SMS to the victim for such a hold.

5.4 **Money already gone.** If the money left through ATM, cheque, AePS, PoS or a wallet, record the exit identifiers (ATM ID, device ID, wallet) on CFCFRMS. There is no duty to pay the victim from the account.

5.5 **Loan or card account.** If the money was credited to a loan or card account, verify its status and hold under s.168 read with s.94 BNSS.

5.6 **KYC update.** The beneficiary bank updates the account's KYC and details (name, address, PAN, type, customer ID, IFSC, branch, mobile, email, other accounts) on CFCFRMS **within one week** of the report.

5.7 **Nodal, pool and escrow accounts.** Hold only the disputed amount; no marker hold; suspend channels only if other measures fail.

## 6 Customer communication

6.1 Tell the Customer that a hold exists and the **specific amount held**. The rest is free to use unless a lawful direction says otherwise. Use the scripts in CS-GDL-007.

6.2 You may give the Customer the LEA's address and contact. This is **not tipping off**, per the FIU-IND circular of 2 June 2025 cited in the MHA SOP. Never disclose who complained.

6.3 Never say whether a Suspicious Transaction Report has been or will be filed (CMP-SOP-003).

## 7 The Customer's grievance and the clocks

| Event | Clock |
|---|---|
| Beneficiary bank KYC update on CFCFRMS | 1 week |
| Bank submits the Customer's grievance to the Grievance Redressal Module | **7 calendar days** of the complaint |
| Investigating officer (IO) directs removal if satisfied | 15 calendar days of receipt |
| Unactioned grievance goes automatically to the District Grievance Officer | After 15 days |
| Review requested by the Customer | Within 15 days; decision within 15 days |
| IO acts on the review and updates the portal | 2 calendar days |
| Bank furnishes information asked for | 2 days |
| Hold lapses absent a lawful direction | **90 calendar days**; the bank writes to the LEA **15 days before** (day 75); the LEA may extend by up to **90 more days** |
| Interim-custody notice to the account holder | 7 calendar days; up to 15 days to appear |

7.1 The branch carries out customer due diligence and EDD before submitting the grievance. A senior citizen or a specially abled Customer may have a representative file. The Customer uses this route, not the RBI Ombudsman, to challenge the freeze (LGL-POL-004 section 7).

7.2 If no lawful direction to continue the hold arrives within 90 days of the grievance, the bank releases it after EDD, unless a court petition is pending or the LEA has asked for an extension.

## 8 Interim custody to the victim

8.1 The MHA SOP has five processes: (1) a single victim, under s.106(3) BNSS, for **below ₹50,000**, and above that only where connected to an FIR with conditions; (2) multiple victims, pro rata where amounts are commingled; (3) the court, under ss.497, 498 and 503 BNSS; (4) attachment and forfeiture under s.107; (5) a direction from the court of jurisdiction.

8.2 The IO gives the account holder notice within 7 calendar days, with up to 15 days to appear. Kosha releases nothing except on the IO's, a Magistrate's or a court's direction, recorded in the ledger and signed by the General Counsel.

8.3 The SOP's text is not clear on a claim of **exactly ₹50,000**. Do not decide it at the desk; refer it to the General Counsel.

## 9 Records

Keep the request, verification log, order, CFCFRMS entries, grievance and all correspondence for at least five years after the matter closes (CMP-POL-006). Records under a law-enforcement hold are not erased in response to a DPDP request (LGL-POL-002).

## 10 Worked examples and edge cases

**10.1 Order smaller than the balance.** A verified notice reports ₹40,000. The account has ₹6,00,000. Put a lien for ₹40,000, leave ₹5,60,000 usable, and tell the Customer the amount. Holding the whole account would go beyond the notice unless the account was reported multiple times or a lawful s.106 order covers it.

**10.2 Email from an unverified address.** An email demands that an account be frozen "urgently". Do not act. The Legal desk verifies by callback to an official directory number. If it cannot be verified the same day, no action is taken and the email is logged; if the matter is real it will arrive through the portal.

**10.3 Lien on a salary account.** The victim reported ₹97,000. The balance is ₹30,000. Hold ₹30,000 and mark ₹67,000. The ₹45,000 salary arrives on the 1st: the marker catches all of it (₹67,000 becomes ₹22,000 remaining). A later credit of ₹50,000 loses ₹22,000 and leaves ₹28,000 usable. The Customer is told the held amount and the grievance route. If the Customer says the money is salary, EDD considers the explanation and the bank forwards it within 7 days; the IO decides in 15.

**10.4 Grievance timeline.** A hold is placed on 2 March 2026. The Customer complains on 10 March; the branch submits on 14 March (within 7 days). The IO should direct removal by 29 March if satisfied. Day 90 counts from the submission: 12 June 2026. The bank writes to the LEA on day 75, **28 May 2026**.

**10.5 Balance zero.** The reported amount has already been withdrawn and the balance is nil. Record the exit identifiers, mark the first-layer hold, send no victim SMS and pay no one.

**10.6 KYC update.** A hold arrives on Monday 2 March 2026. The KYC and account details are on CFCFRMS by Monday 9 March.

**10.7 Ombudsman.** A Customer says they will complain to the RBI Ombudsman about the freeze. Tell them it is excluded as compliance with a law-enforcing authority's order; their route is the grievance process above.

## 11 Related documents

- CS-GDL-007 Frozen Account Communication Guide
- CMP-SOP-003 STR and CTR Filing to FIU-IND SOP; CMP-SOP-004 Customer Due Diligence and Enhanced Due Diligence SOP
- LGL-POL-001 Savings Account Terms and Conditions; LGL-POL-004 Grievance Redressal Policy
- RSK-PBK-004 Mule Account Detection Playbook
