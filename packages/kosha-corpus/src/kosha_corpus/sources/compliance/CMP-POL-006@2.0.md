---
doc_code: CMP-POL-006
version: "2.0"
review_due: 2027-04-01
regulatory_refs:
  - "Prevention of Money-laundering Act, 2002, ss.12(1), 12(3), 12(4), 12AA(4)"
  - "Prevention of Money-laundering (Maintenance of Records) Rules, 2005, rr.4, 7(2), 9(9A), 10"
  - "Master Direction – Know Your Customer (KYC) Direction, 2016 (record-management instructions)"
  - "Banking Companies (Period of Preservation of Records) Rules, 1985"
  - "CERT-In Directions under s.70B(6) of the Information Technology Act, 2000, 28 April 2022, direction (iv)"
  - "Digital Personal Data Protection Act, 2023, s.8(7)"
tags: [retention, pmla, erasure, legal-hold, logs, records]
revision_history:
  - { version: "2.0", date: 2025-04-01, summary: "Added the retention schedule table, the legal-hold rule and the erasure and 180-day log interplay; rejected applications given a five-year period." }
  - { version: "1.1", date: 2023-04-03, summary: "Clarified that identification records run from the later of end of relationship and closure of the Account." }
---

## 1 Purpose

This policy fixes how long Kosha keeps the records it holds for the Partner Bank under the Prevention of Money-laundering Act, 2002 ("PMLA"), when the period starts, and what overrides it. It is the single source Kosha staff use before deleting or archiving a customer record.

## 2 Scope

It covers transaction records, identification records, reports to FIU-IND and their working papers, EDD information, V-CIP recordings and the system logs that evidence them, whether paper or electronic. Retention of marketing, engineering and HR records is outside this policy.

## 3 Policy statements

1. **Transaction records** are kept for at least **five years from the date of the transaction**, in a form that lets a single transaction be reconstructed: its nature, amount and currency, date and parties (PMLA s.12(1), s.12(3); PML Rules r.4).
2. **Identification records** are kept for at least **five years after the business relationship has ended or the Account has been closed, whichever is later** (PMLA s.12(4)). They include the evidence of identity of Customers and beneficial owners, updated identification data, the Account file, business correspondence and the results of any analysis undertaken, including the analysis behind a decision not to file an STR.
3. Records are kept so that they can be retrieved easily and quickly and produced swiftly to a competent authority, in hard or soft form.
4. After uploading a Customer's KYC record to the Central KYC Records Registry, Kosha keeps a copy of the identity records as well (PML Rules r.10(1)); see ONB-SOP-005.
5. Where a Customer is a non-profit organisation, the record of its registration on the NITI Aayog DARPAN portal is kept for five years after the relationship ends or the Account is closed, whichever is later (PML Rules r.9(9A)).
6. Enhanced due diligence information for specified transactions is kept five years from the transaction date (PMLA s.12AA(4)).
7. **Legal hold overrides the schedule.** Original records that are the subject of legal proceedings, or covered by a request or order from law enforcement, are preserved until final disposal, whatever the schedule says (LGL-SOP-005).
8. Deletion is never automatic at the end of a period: the Head of KYC Operations confirms that no hold, open investigation or open alert exists, and the Data Protection Officer is told.

## 4 Retention schedule

| Record class | Clock starts | Minimum period | Rule |
|---|---|---|---|
| Transaction records (domestic and international) | Date of the transaction | 5 years | PMLA s.12(3) |
| Identity evidence, Account file, correspondence, analysis | Later of end of relationship and closure of the Account | 5 years | PMLA s.12(4) |
| Copy of KYC identity records after CKYCR upload | Same as identity records | 5 years | PML Rules r.10(1) |
| NPO DARPAN registration record | Later of end of relationship and closure | 5 years | PML Rules r.9(9A) |
| EDD information (specified transactions) | Date of the transaction | 5 years | PMLA s.12AA(4) |
| STR, CTR, NTR, CCR and CBWTR copies and acknowledgements | Date of filing | 5 years (Principal Officer holds the copy) | PML Rules r.7(2); Kosha policy for the period |
| Wire-transfer information held by an intermediary that cannot pass it on | Date of receipt | 5 years | KYC Master Direction |
| V-CIP recordings and activity logs | Date of the session | As for identity records; stored only in India, time-stamped and searchable | KYC Master Direction |
| Rejected applications (no relationship created) | Date of rejection | 5 years | **Kosha policy**: the sources set no period; kept because the reasoning may feed an STR assessment |
| System logs (access, application) | Date of log | Rolling 180 days, within India | CERT-In direction (iv) |

The rows labelled "Kosha policy" are internal choices and can be changed by the Chief Compliance Officer; the other rows are legal minimums.

## 5 Where other rules meet this one

### 5.1 Erasure requests

A Customer may ask Kosha to erase personal data. Section 8(7) of the Digital Personal Data Protection Act, 2023, once in force, requires erasure when consent is withdrawn or the purpose is served, unless retention is necessary for compliance with a law; the PMLA is such a law. The Act's erasure duty commences on 13 May 2027. Until then Kosha applies the same rule as policy. Kosha therefore keeps the identification records and the transaction records for the PMLA period and tells the Customer in writing what is kept, why, and until when. Data not needed by any law (for example marketing preferences) is erased on request. The Act's own illustration of a bank closing a savings account and keeping identity records for the period the law requires is the model. See LGL-POL-002 and LGL-POL-006.

### 5.2 CERT-In logs

CERT-In's 28 April 2022 direction requires logs of all ICT systems to be enabled and kept securely for a rolling 180 days within India. A log is not deleted on day 181 if it is also part of a transaction record, an open investigation or a legal hold. Where a log is only a log, it may be deleted after 180 days. See RSK-SOP-007.

### 5.3 Preservation schedule

The Partner Bank's general record-preservation periods under the Banking Companies (Period of Preservation of Records) Rules, 1985 are not restated here. Where they are longer than the periods above for a class of record, the longer period applies.

## 6 Edge cases and worked examples

1. **Relationship ended before the Account was closed.** The last service ended on 1 January 2025 and the Account was closed on 1 March 2025. Identification records run from the later date: they are kept until 1 March 2030.
2. **Erasure request on an Account closed three years ago.** An Account closed on 10 June 2022. On 10 June 2025 the former Customer asks for everything to be erased. Identification records and the Account file are kept until 10 June 2027. Kosha erases marketing profiles and app analytics at once, applying the erasure rule of DPDP Act s.8(7) as policy until the Act's erasure duty commences, and replies that the KYC file and statements stay until 10 June 2027, after which they are deleted within 90 days if no hold applies.
3. **Transaction record on an open Account.** A ₹25,000 NEFT credit on 8 August 2021 in an Account still open. The transaction record may be released from the PMLA period on 8 August 2026 if the Account file is not needed, but the identification clock has not started because the relationship continues. Kosha keeps the Account file whole.
4. **Records under a law-enforcement hold.** A closed Account's five-year period ends on 30 September 2025, but a police request received on 12 August 2025 covers it. The records are held until final disposal and the deletion is blocked.
5. **A rejected applicant.** An application rejected on 14 February 2025 is kept until 14 February 2030 even though no relationship was created.
6. **Vendor log with PAN in it.** A vendor's debug log holds PAN and is 200 days old. The CERT-In period has passed, so the log can be deleted, unless it is evidence in an open investigation. See CMP-POL-008 if the log sits outside India.

## 7 Governance

The Chief Compliance Officer owns this policy and approves any change to a Kosha-policy row. The Data Protection Officer is consulted on erasure. Internal Audit samples deletions annually.

## 8 Breach

Deleting a record inside its period, or keeping a record without a basis after it, is reported to the Chief Compliance Officer within one working day (working day as defined in CORP-GDL-006). A failure to produce a record to an authority is escalated to the Principal Officer.

## 9 Review

Reviewed at least every two years. The next review is due on 1 April 2027.

## 10 Related documents

CMP-POL-001, CMP-SOP-003, CMP-SOP-004, CMP-POL-008, LGL-SOP-005, LGL-POL-002, LGL-POL-006, ONB-SOP-005, RSK-SOP-007.
