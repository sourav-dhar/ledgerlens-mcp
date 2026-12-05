# STR and CTR Filing to FIU-IND SOP

| Document control | |
|---|---|
| Document code | CMP-SOP-003 |
| Version | 4.0 |
| Status | Effective |
| Effective date | 2025-12-15 |
| Review due | 2026-12-15 |
| Department | Compliance |
| Document type | SOP |
| Owner | Principal Officer |
| Approver | Designated Director |
| Classification | Restricted |
| Regulatory references | Prevention of Money-laundering (Maintenance of Records) Rules, 2005, rr.2(1)(g), 3(1), 7, 8; Prevention of Money-laundering Act, 2002, ss.12, 13, 14; FIU-IND, Reporting Format – Introduction (FINnet 2.0 / FINGate 2.0), v1.14, effective 18 June 2024; FIU-IND, User Manual FINGate 2.0 – Reports, v1.6, 12 June 2023; Reserve Bank of India (Commercial Banks – Know Your Customer) Directions, 2025, paras 17(2), 19, 51, 52-55 |
| Tags | str, ctr, ntr, ccr, cbwtr, fiu-ind, finnet, tipping-off |

> Kosha Financial and Nilgiri Bank are fictional. The regulations cited are real; nothing here is legal or compliance advice.

## Revision history

| Version | Date | Summary |
|---|---|---|
| 4.0 | 2025-12-15 | Moved to FINGate 2.0 report formats and the Commercial Banks – KYC Directions, 2025; separated the working-day definition from the statutory clocks; added the corrected-STR steps. |
| 3.2 | 2024-07-01 | Added the v1.14 FINnet 2.0 reporting format. |

## 1 Purpose and scope

This SOP sets out how Kosha prepares and files reports to the Financial Intelligence Unit – India ("FIU-IND") for the Partner Bank: the Cash Transaction Report ("CTR"), Suspicious Transaction Report ("STR"), Non-profit Organisation Transaction Report ("NTR"), Counterfeit Currency Report ("CCR") and Cross-border Wire Transfer Report ("CBWTR"). It implements CMP-POL-001 §3.4 and receives alerts from CMP-SOP-002.

## 2 Roles and the reporting-entity arrangement

The Partner Bank is the reporting entity. Its Principal Officer is the officer on record with FIU-IND and files every report on the Partner Bank's FINnet registration, keeping a copy of each (PML Rules r.7(2)). Kosha's Financial Crime Operations prepares the reports and hands them to the Principal Officer; Kosha has no officer of its own who files. Every STR needs a maker (L2 investigator) and a checker (Head of Financial Crime Operations) before it goes to the Principal Officer, who files it. The names of the Designated Director and the Principal Officer are on record with FIU-IND (r.7(1)).

## 3 Reports, thresholds and formats

| Report | Triggers when | Operator | Due |
|---|---|---|---|
| CTR | A cash transaction of more than ₹10,00,000 (or foreign-currency equivalent); or a series of integrally connected cash transactions each below ₹10,00,000 whose total in a calendar month is more than ₹10,00,000 | "more than" | 15th of the next month |
| NTR | Any receipt by a non-profit organisation of more than ₹10,00,000, in cash or not | "more than" | 15th of the next month |
| CCR | A cash transaction in which forged or counterfeit notes were used as genuine, or a valuable security or document was forged to enable the transaction | any value | 15th of the next month |
| CBWTR | A cross-border wire transfer of more than ₹5,00,000 where the origin or destination is in India | "more than" | 15th of the next month |
| STR | A suspicious transaction, attempted or completed, in any instrument or channel | no threshold | promptly; not later than 7 working days after the Principal Officer is satisfied |
| Property report | Immovable property of ₹50,00,000 or more registered by the reporting entity | "or more" | quarterly, 15th after the quarter; **not applicable**, Kosha registers no property |

(PML Rules r.3(1)(A)-(F), r.8(1)-(3).) A monthly aggregate of exactly ₹10,00,000 is not reportable; ₹10,00,001 is.

Report formats on FINGate 2.0: KYC profile `KC1` (individual) and `KC2` (non-individual); cash at ATM `TC1`; cash at branch `TC2`; card transactions `TS11`; cross-border wire `CB1`; counterfeit `CC1`; NEFT/RTGS `TS1`; IMPS `TS2`; UPI `TS3`; wallet `TS6`; general transaction `GT1`; Grounds of Suspicion `GS1` (STR only). KYC data is mandatory for customer reports except card transaction `TS11` and non-customer ATM cash; for a CCR it is supplied if available.

## 4 Due dates and the working-day convention

### 4.1 Monthly reports

The PML Rules say "by the 15th day of the succeeding month". The sources Kosha relies on state no carry-over when the 15th is a Sunday or holiday. Kosha's rule (internal, not regulatory) is: when the 15th is a Sunday or a holiday, file on the last working day before it. A CTR for cash handled in March is due by 15 April. May 2025 reports were due by 15 June 2025, a Sunday. Saturday 14 June 2025 was a second Saturday, not a working day, so Kosha filed by Friday 13 June 2025.

### 4.2 Counting working days for an STR

The statutory outer limit is **seven working days** after the Principal Officer is satisfied that the transaction is suspicious. The PML Rules say "promptly"; the seven-working-day limit comes from FIU-IND's FAQ and runs from the Principal Officer being satisfied, not from the alert date. Kosha counts working days (working day as defined in CORP-GDL-006): every day except Sundays, the second and fourth Saturdays, and public holidays on the Partner Bank's list. Saturdays that are not a second or fourth Saturday count. The day of satisfaction is day 0, and day 1 is the next working day.

Each day of delay in filing, and each day of delay in rectifying a mis-reported transaction, is a separate violation (r.8(4)); the penalty is ₹10,000 to ₹1,00,000 per failure (PMLA s.13(2)).

## 5 Suspicious transaction reports

### 5.1 Trigger and decision

A suspicious transaction is one that, to a person acting in good faith, gives reasonable ground to suspect proceeds of a scheduled offence regardless of value, appears unusually or unjustifiably complex, appears to have no economic rationale or bona fide purpose, or gives reasonable ground to suspect terror financing (r.2(1)(g)). It includes an attempted transaction (PMLA s.12(1)(b), "whether attempted or executed"). If due diligence cannot be completed, the Customer or applicant is not onboarded and an STR is considered (KYC Directions 2025 para 17(2)); where due diligence would tip off a suspect, stop and file instead (para 19).

### 5.2 Preparing the report

1. L2 completes the narrative; at least one grounds-of-suspicion tag is mandatory in `GS1`; narration may run to 20,000 characters, and attachments are allowed.
2. Attach the relevant transaction formats (`TS1`-`TS3`, `TC1`-`TC2`, `CB1`, `TS6`, `TS7`, `TS9`, `TS11`, `GT1`) and KYC profile.
3. Checker review within one working day.
4. The Principal Officer records the date of being satisfied. That date starts the clock.

### 5.3 Filing and accounts

File through FINGate 2.0 by interactive web form (low volume), bulk report-preparation application (CSV or JSON with digital signature or Aadhaar e-Sign), or the API route. Save the acknowledgement with the case. Filing an STR does not restrict the Account: do not freeze or limit an Account merely because an STR was filed (KYC Directions 2025 para 54). Any restriction needs its own authority, for example LGL-SOP-005.

### 5.4 Corrected STR

If a filed report has an error or missing data, the Principal Officer opens a correction case the day the error is found, files the corrected report through the route FIU-IND prescribes, and records the original and corrected reference. Because each day of delay in rectifying a mis-reported transaction is a separate violation, the correction clock is not extended by an internal review.

## 6 CTR, NTR, CCR and CBWTR

Financial Crime Operations runs the monthly aggregation after month end. "Integrally connected" is defined by Kosha as all cash transactions of one Customer across every Account under the same CIF number, plus cash deposits made by one identified depositor into other Customers' Accounts. The Rules do not define the term; this is a Kosha policy choice. A transaction that is both reportable in a CTR and suspicious is reported in the monthly CTR and also as an STR.

## 7 Confidentiality and tipping-off

The fact that records are maintained, or that information is furnished to FIU-IND, is confidential (PMLA s.12(2); r.8(6)). Customer-facing messages, support macros and rejection letters never mention a report. Staff who file or support a report are protected by PMLA s.14 when acting in good faith. A branch or support employee who suspects tipping-off by a colleague raises it with the Principal Officer, and may use CMP-POL-010.

## 8 Edge cases and worked examples

1. **Exactly ₹10,00,000 in cash.** A Customer deposits ₹10,00,000 at a cash deposit machine on 3 March. Not a CTR item: the rule is "more than" ₹10,00,000. A deposit of ₹10,00,001 is. Both are reviewed under CMP-SOP-002 for `structuring`.
2. **Five deposits aggregating above ₹10 lakh.** Five cash deposits of ₹2,50,000 each in a month in one Account total ₹12,50,000, more than the threshold although each is far below it. Reportable as a connected series, due by the 15th of the next month.
3. **Attempted and abandoned transaction.** A walk-in at a Partner Bank cash point tries to deposit ₹14,00,000, then leaves when asked for PAN. No money moved but the attempt is reportable as an STR if the Principal Officer is satisfied. Suppose the Principal Officer records satisfaction on Monday 5 January 2026; counting Tuesday 6 January as day 1, the STR is due by Wednesday 14 January 2026 (days 1 to 4 are Tuesday 6 to Friday 9 January; Saturday 10 January is a second Saturday and Sunday 11 January a Sunday, neither counts; days 5 to 7 are Monday 12 to Wednesday 14 January, assuming no public holiday on the Partner Bank's list in the period).
4. **Counterfeit note.** A ₹500 note in a ₹5,000 deposit is found to be counterfeit. No CTR threshold is crossed, yet a CCR is due by the 15th of the next month, because the CCR has no value threshold.
5. **NPO receipts.** A registered non-profit organisation receives ₹12,00,000 by NEFT in a month. An NTR is due: NTR covers all receipts, not only cash, and the NPO's record must be registered on NITI Aayog's DARPAN portal (KYC Directions 2025 para 51).
6. **Split cross-border payments.** A remittance of ₹4,90,000 is followed by one of ₹30,000. Each is below the "more than ₹5,00,000" line, so no CBWTR is due for either. The Rules do not say how split wires are aggregated, so Kosha sends the pair to alert review for an STR assessment rather than filing a CBWTR.
7. **Frozen under a UAPA order.** If an Account is frozen under an order under UAPA s.51A, an STR covering all transactions carried out or attempted is filed (CMP-SOP-005 §5).
8. **Corrected STR.** An STR filed on 20 January shows a wrong UTR on one `TS1` row, found on 23 January. The correction case opens on 23 January and the corrected report is filed the same week; waiting until the next month-end would add days of separate violation.

## 9 Records

A copy of each report and its acknowledgement is retained by the Principal Officer (r.7(2)) with the case file, for at least five years under CMP-POL-006.

## 10 Related documents

CMP-POL-001, CMP-SOP-002, CMP-SOP-004, CMP-SOP-005, CMP-POL-006, CMP-GDL-007, CMP-POL-010, LGL-SOP-005.
