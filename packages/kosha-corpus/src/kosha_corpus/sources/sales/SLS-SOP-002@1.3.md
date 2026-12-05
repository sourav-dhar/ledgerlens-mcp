---
doc_code: SLS-SOP-002
version: "1.3"
review_due: 2026-10-13
regulatory_refs:
  - "Reserve Bank of India, Master Direction – Know Your Customer (KYC) Direction, 2016, as amended: the bank, not the employer, remains responsible for customer identification, whoever collects the documents"
  - "Digital Personal Data Protection Act, 2023: employee data supplied by an employer is personal data and needs a recorded notice and consent or lawful basis"
  - "Prevention of Money-laundering Act, 2002 and Prevention of Money-laundering (Maintenance of Records) Rules, 2005: due diligence on a legal-entity customer and its beneficial owners"
  - "Reserve Bank of India instructions on minimum balance and inoperative accounts: one month's notice before a minimum-balance change; no penal charge on an inoperative account"
tags: [salary-account, corporate, kyb, bulk-onboarding, payroll-file, conversion, exit]
revision_history:
  - { version: "1.3", date: 2025-10-13, summary: "Added the employer-in-screening and NRI-employee edge cases; payroll file now carries amount_paise as an integer; conversion rule restated as three consecutive calendar months with 30 days' notice." }
  - { version: "1.2", date: 2025-03-17, summary: "Added a bulk-credit file upload (JSON) as an alternative to the CSV file." }
  - { version: "1.1", date: 2024-08-05, summary: "Employee invitations replaced HR collection of documents." }
  - { version: "1.0", date: 2023-11-20, summary: "First issue." }
---

## 1 Purpose

This SOP sets out how Corporate Sales ties up with an employer to offer `savings_salary` accounts to its employees, from the employer's due diligence to exit. It ensures that every employee is individually verified, that salary files credit correctly, and that nobody is penalised when a salary stops.

## 2 Scope

It applies to Corporate Sales, KYC Operations, Onboarding Operations, Payment Operations and Financial Crime Operations whenever a company, LLP, partnership or government body is onboarded as a salary-account employer. It does not cover current accounts for the employer itself (ONB-SOP-001) or loans offered to employees.

## 3 Definitions and roles

| Term | Meaning |
|---|---|
| Employer | The legal entity that pays salaries into Kosha accounts |
| KYB | Know-your-business due diligence on the employer, applying CMP-SOP-004 to a legal entity |
| Payroll file | A CSV or JSON file listing the salary credits for one pay run |
| Salary-stop | No salary credit tagged with the employer's code in three consecutive calendar months |

| Role | Responsibility |
|---|---|
| Head of Corporate Sales | Owns this SOP; approves medium-risk tie-ups |
| Relationship manager (Corporate Sales) | Runs the tie-up and the employer relationship |
| KYC Operations | Performs KYB and screening |
| Onboarding Operations | Onboards employees under ONB-SOP-001 |
| Payment Operations | Processes payroll files and returns |
| Financial Crime Operations | Handles screening hits on employers |

## 4 Procedure

### 4.1 Employer eligibility and KYB

1. The employer must employ at least 25 people on payroll (Kosha's own threshold) and must not be an entity Kosha has declined within the last 12 months.
2. The relationship manager collects: certificate of incorporation or registration, the entity's PAN, the board resolution or authority letter naming signatories, the list of beneficial owners, GST registration, and the latest audited accounts.
3. KYC Operations completes KYB within 3 working days after complete documents are received (a Kosha target, not a regulatory time limit).
4. KYC Operations screens the entity, its directors and its beneficial owners under CMP-SOP-005 and assigns a risk category (`low`, `medium`, `high`) under CMP-SOP-004.
5. A `high` risk employer needs Enhanced Due Diligence and the written approval of the Head of KYC Compliance as well as the Head of Corporate Sales. A `medium` risk employer needs the Head of Corporate Sales; `low` is approved by the relationship manager's line manager.

### 4.2 The tie-up agreement

The agreement runs for two years and renews for one year at a time. It must contain: the employer's code; the payroll calendar and cut-off times; the file formats (section 4.4); a statement that employees are invited individually and are not obliged by Kosha to accept; the data-sharing terms on the template LGL-TPL-003; the notice periods for exit (section 4.6); and a clause that no insurance, credit card or loan is a condition of the salary account. Kosha does not tie the salary account to any other product.

### 4.3 Bulk onboarding with individual KYC

1. The employer uploads a roster: `employee_ref`, name, mobile number, date of joining. It must **not** upload Aadhaar or other identity documents.
2. Onboarding Operations sends each employee an invitation link. The employee completes onboarding under ONB-SOP-001 on their own device, with their own KYC and consent, recorded as in LGL-POL-006. The employer's HR team is only an introducer; the Partner Bank remains responsible for KYC.
3. Time targets: same working day with e-KYC; next working day when paper documents are used. Invitations lapse after 30 days; reminders go out on day 7 and day 14.
4. The account is opened at the KYC level the employee reaches (`min_kyc`, `full_kyc` or `v_cip`). Credits are limited to what that level allows until the employee upgrades under ONB-SOP-003.

### 4.4 Salary credit files

| Format | Detail |
|---|---|
| CSV | UTF-8, one header row, columns `employer_code`, `file_ref`, `employee_ref`, `cif_number` (10 digits), `amount_paise`, `value_date`, `narration` |
| Bulk-credit file upload | The same fields as JSON, uploaded as a file; the `file_ref` makes a re-upload of the same file harmless (rule 2 below) |

`amount_paise` is an integer: ₹52,000.00 is written `5200000`. Decimals are rejected.

Cut-off: a file received by 16:00 IST on a working day is credited on that day's value date; later files carry the next working day. Processing rules:

1. A file is processed only when the employer's funding equals the file total.
2. A duplicate `file_ref` is rejected, never credited twice.
3. A row for an account that cannot take a credit (`closed`, `deceased_claim_pending`, or under a credit or total freeze) is returned to the employer within the same settlement cycle with the generic reason "account cannot accept credit". The employer is never told why.
4. The credit is made on the value date of the file, not on the day the employee logs in.

### 4.5 Conversion to `savings_regular` when salary stops

1. A monthly job flags every `savings_salary` account with no salary credit from its employer code in three consecutive calendar months.
2. Before acting, the relationship manager asks the employer whether the delay is a payroll delay or a departure. If the employer confirms the employee is still employed, the flag is cleared.
3. Otherwise the employee gets a notice (app message and email) of 30 days that the account will become `savings_regular`, with the ₹2,500 AMB requirement and penal charge set out as in SLS-POL-001 §2.2, and the right to close the account free of cost.
4. The change takes effect no earlier than the 31st day after the notice. The account number and CIF number do not change; no conversion fee is charged.
5. A penal charge for a shortfall can arise only after the one-month notice of the new requirement and a further one month from the shortfall message.
6. An account that is already inoperative is converted without any penal charge.

### 4.6 Exit

Either party gives 90 days' written notice. During the notice the employer may keep sending files. At the end, every employee account gets the 30-day notice in section 4.5 and converts to `savings_regular`; nothing is closed without the employee's request. The employer's code is retired and its outstanding files are processed or returned.

## 5 Exceptions and edge cases

### 5.1 An employer that is itself flagged in screening

A `potential_match` on the employer, a director or a beneficial owner stops onboarding at once. KYC Operations passes it to Financial Crime Operations under CMP-SOP-005; no employee is invited until it is cleared. A `true_match` ends the tie-up: Financial Crime Operations informs the Principal Officer, and Corporate Sales gives the employer no reason (tipping-off is prohibited under CMP-POL-001). If the flag arises after go-live, new payroll files are held, existing employee accounts continue as ordinary customer accounts, and employees are not told of the employer's flag.

### 5.2 An employee who is an NRI

An employee who is, or becomes, a non-resident cannot be given a resident `savings_salary` account. Onboarding Operations applies ONB-SOP-007 to decide the right account. The employee's row in a payroll file is held for up to 5 working days awaiting that outcome, then returned to the employer if the account is still not ready.

### 5.3 HR sends scans of Aadhaar

If an employer's HR emails scanned Aadhaar cards, Corporate Sales must not use them for onboarding or forward them. The email is deleted within 7 days after the Data Protection Officer is told, and the employees are invited individually as in section 4.3.

## 6 Worked examples

**Example 1: funding mismatch.** File `PAY-2025-09` has 214 rows totalling `1284500000` paise, that is ₹1,28,45,000. The employer's funding credit is ₹1,28,00,000. The ₹45,000 difference means the file is held, the employer is told, and no part is credited unless the employer instructs a partial run.

**Example 2: conversion dates.** An employee's last salary credit is on 28 February 2025. There is none in March, April or May. On 1 June 2025 the job flags the account, the employer confirms the employee has left, and the notice is sent on 2 June. The account becomes `savings_regular` on 3 July 2025 at the earliest. The first full AMB month under the new requirement is August 2025; if the AMB falls to ₹1,700 (shortfall ₹800, 32%, so the 3% slab), the shortfall message goes out on 1 September 2025 and the earliest recovery of the ₹24.00 charge plus ₹4.32 GST is 1 October 2025.

**Example 3: KYB timing.** Complete documents arrive on Tuesday 7 October 2025. The 3-business-day target is met if KYB closes by Friday 10 October 2025. An employer rated `high` needs EDD and the Head of KYC Compliance's approval, so that target does not apply.

**Example 4: late file.** A file arrives at 16:20 IST on Thursday 9 October 2025. It is after the 16:00 IST cut-off, so the value date is Friday 10 October 2025.

## 7 Related documents

Digital onboarding: ONB-SOP-001. KYC upgrade: ONB-SOP-003. NRI onboarding: ONB-SOP-007. Due diligence: CMP-SOP-004. Screening: CMP-SOP-005. Schedule of charges: SLS-POL-001. Conduct when visiting an employer's premises: CORP-POL-002 §8. Consent: LGL-POL-006. Data-sharing template: LGL-TPL-003. Records of this SOP (agreement, KYB file, files and returns) are kept for five years after the tie-up ends.
