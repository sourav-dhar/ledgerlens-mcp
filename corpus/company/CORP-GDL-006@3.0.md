# Corporate Glossary

| Document control | |
|---|---|
| Document code | CORP-GDL-006 |
| Version | 3.0 |
| Status | Effective |
| Effective date | 2026-06-01 |
| Review due | 2027-06-01 |
| Department | Company |
| Document type | Guideline |
| Owner | Company Secretary |
| Approver | Chief Compliance Officer |
| Classification | Public |
| Regulatory references | Reserve Bank of India (Commercial Banks – Know Your Customer) Directions, 2025, definitions; Prevention of Money-laundering (Maintenance of Records) Rules, 2005; Digital Personal Data Protection Act, 2023, section 2 (definitions) |
| Tags | glossary, definitions, terminology, kyc, payments, aml, data-protection |

## Revision history

| Version | Date | Summary |
|---|---|---|
| 3.0 | 2026-06-01 | Extended to more than 80 terms; added data protection, incident and resilience terms; aligned wording with the Kosha repository glossary. |
| 2.0 | 2025-03-03 | Added payments and complaint terms. |
| 1.0 | 2023-08-14 | First issue. |

> Kosha Financial and Nilgiri Bank are fictional. The regulations cited are real; nothing here is legal or compliance advice.

## 1 How to use this glossary

This glossary gives the meaning that Kosha Financial Services Private Limited ("Kosha") attaches to a term in its documents, systems and conversations with Customers. It follows the glossary kept with Kosha's platform code. Where a term has a regulatory definition, the regulation prevails over the plain wording here. The **Avoid** column names words that mean something different or are too vague; use the preferred term in procedures, tickets and Customer messages. System values such as `active` or `potential_match` are written in code font as they appear in the systems.

## 2 People and organisations

| Term | Meaning | Avoid |
|---|---|---|
| Customer | A person or sole proprietor who holds one or more Accounts, identified by a CIF number | User, client, account holder |
| CIF number | The permanent 10-digit identifier for a Customer, stable across all their Accounts | Customer number |
| Persona | The behavioural archetype of a Customer: salaried, student, gig worker, SME owner, NRI or senior citizen | Segment |
| Segment | The commercial tier a Customer is served in: mass, affluent or premium | Persona, tier |
| Staff member | A Kosha employee who acts through an agent and holds exactly one Role | User, operator |
| Role | The job function that decides what a Staff member may see and do | Permission, group |
| Partner Bank | Nilgiri Bank Limited, whose deposits, accounts and cards Kosha's Customers hold; Kosha operates under an outsourcing agreement | The bank (ambiguous) |
| Nominee | A person the Customer names to receive the Account balance on the Customer's death | Beneficiary |
| Designated Director | The director named under the money-laundering rules to ensure overall compliance | Compliance head |
| Principal Officer | The Partner Bank's officer on record with FIU-IND, who files every report; Kosha's Financial Crime Operations prepares the reports and hands them over, and Kosha has no officer of its own who files | MLRO |
| Nodal Officer | The officer who handles a Customer complaint at the first formal level | Grievance clerk |
| Principal Nodal Officer | The senior officer who owns grievance redress and receives escalations from Nodal Officers | |
| Internal Ombudsman | The official at the Partner Bank who reviews a rejected complaint before it can go to the RBI Ombudsman | |
| Lending service provider (LSP) | Kosha acting as an agent of the Partner Bank to distribute loans; the loan is the Partner Bank's | Lender |
| Direct selling agent (DSA) | A person or firm outside Kosha's staff engaged to sell products | Agent (ambiguous) |

## 3 Accounts and money

| Term | Meaning | Avoid |
|---|---|---|
| Account | A deposit relationship (savings, salary, current, fixed or recurring deposit) owned by one Customer | Wallet, profile |
| BSBD | Basic Savings Bank Deposit account with free minimum facilities and no minimum balance; one per person | Zero-balance account |
| Ledger balance | The balance implied by every posted entry on an Account | Balance (ambiguous) |
| Available balance | Ledger balance minus Holds: what the Customer can spend now | Usable balance |
| Hold | An amount earmarked and unavailable for spending, pending an outcome | Block (used for cards) |
| Lien | A legally enforceable claim on an Account balance, typically under a court or regulator order | Hold |
| Freeze | A restriction on an Account: debit freeze stops money leaving, credit freeze stops money arriving, total freeze stops both | Block, lock |
| Dormant account | An Account with no Customer-initiated activity for 12 months, flagged for reactivation outreach | Inactive account |
| Inoperative account | An Account with no customer-induced transaction for over 24 months; Re-KYC is needed before it can be operated again | Dormant account |
| Customer-induced transaction | A financial or non-financial transaction, or a KYC update, made by or at the behest of the Customer; a standing instruction or auto-renewal counts | Customer-initiated (informal) |
| Journal entry | A balanced set of Postings recording one economic event | Booking |
| Posting | One signed amount against one ledger account in a Journal entry; the Postings of an entry sum to zero | Line item |
| GL account | A general-ledger account that Postings land in, such as `customer_deposits`, a rail's settlement account or suspense | Ledger |
| Paise | The smallest rupee unit; amounts are stored as integer paise (100 paise = ₹1) in `*_paise` fields | Decimal rupees |

## 4 Payments

| Term | Meaning | Avoid |
|---|---|---|
| Transaction | A single movement of money into or out of an Account through one Rail | Payment, transfer |
| Rail | The network a Transaction travels on: UPI, IMPS, NEFT, RTGS, card, ATM, NACH or internal | Channel |
| Channel | The touchpoint where a Transaction was initiated: app, web, POS, ATM or API | Rail |
| VPA | A UPI virtual payment address such as `name@kosha` | UPI ID |
| UTR | The unique reference a clearing network gives an IMPS, NEFT or RTGS Transaction | Reference number |
| RRN | The 12-digit retrieval reference number of a UPI or card Transaction | Reference number |
| Beneficiary | A saved payee Account, subject to a Cooling period after it is added | Payee |
| Cooling period | The window after a Beneficiary is added in which transfers to it are capped | Grace period |
| Credit delayed | The Customer's Account is debited but the beneficiary bank has not yet credited the recipient | Stuck payment |
| Deemed success | A UPI Transaction treated as successful because the beneficiary bank timed out after approval, pending confirmation or reversal | Assumed success |
| Reversal | Return of a debited amount after a Transaction fails downstream | Refund |
| Refund | A merchant-initiated return of money for a completed purchase | Reversal |
| TAT | The regulator-set turnaround time within which a failed Transaction is resolved; beyond it the Customer is owed compensation | SLA |
| Working day | Every day except Sundays, the second and fourth Saturdays, and public holidays on the Partner Bank's holiday list. A rule that counts days differently (calendar days, or a regulator's own definition) says so where it is used | Business day |
| NACH | The mandate-based debit system for recurring collections | Standing instruction |

## 5 Know your customer

| Term | Meaning | Avoid |
|---|---|---|
| KYC profile | The record of how a Customer was identified, the KYC status and the next review date | KYC (alone) |
| Min-KYC | Limited verification (for example by Aadhaar OTP) that permits restricted use until Full KYC | Basic KYC |
| Full KYC | Complete identity and address verification permitting unrestricted use | Complete KYC |
| V-CIP | Video-based Customer Identification Process: live video verification by a trained Kosha official | Video KYC |
| OVD | An Officially Valid Document accepted as proof of identity or address; a PAN card alone is not an OVD | ID proof |
| CKYC number | The 14-digit identifier (KIN) in the Central KYC Registry | KIN |
| Re-KYC | The periodic refresh of a KYC profile: every 2, 8 or 10 years for high, medium or low risk Customers | Renewal |
| Risk category | The money-laundering risk rating `low`, `medium` or `high` that drives Re-KYC and monitoring depth | Risk score |
| KYB | Know Your Business: due diligence on an employer or business before a tie-up | |
| FATCA and CRS | Self-certifications of tax residence that NRI Customers and others give for international tax-information exchange | |
| NRE and NRO | Non-resident external and non-resident ordinary rupee accounts, which differ in repatriability and tax | |

## 6 Financial crime and sanctions

| Term | Meaning | Avoid |
|---|---|---|
| PEP | A politically exposed person, or a close associate or relative, who needs enhanced due diligence | VIP |
| Screening | Checking a name against sanctions and PEP lists, giving `clear`, `potential_match` or `true_match` | Name check |
| AML alert | A signal raised when activity matches a typology rule, to be investigated by an analyst | Flag |
| Typology | A recognised pattern such as `structuring` or `mule_account` | Scenario |
| Mule account | An Account used to receive and rapidly pass on illicit funds for others | Money mule |
| STR | A Suspicious Transaction Report filed with FIU-IND; attempted and abandoned transactions can be reported | SAR |
| CTR | A Cash Transaction Report to FIU-IND for cash above ₹10,00,000 ("more than", so exactly ₹10,00,000 is not reportable) | Large cash report |
| NTR, CCR, CBWTR | Non-profit organisation, counterfeit currency and cross-border wire transfer reports to FIU-IND | |
| FIU-IND | The Financial Intelligence Unit - India, which receives these reports | |
| Tipping-off | Telling a Customer or anyone else that a report has been or may be filed; prohibited | |
| UAPA s.51A | The provision under which the government orders freezing of assets of listed persons | |
| NCRP, I4C, 1930 | The National Cybercrime Reporting Portal, the Indian Cyber Crime Coordination Centre and the cyber-fraud helpline | |

## 7 Disputes and complaints

| Term | Meaning | Avoid |
|---|---|---|
| Dispute | A Customer's formal challenge to a Transaction, tracked to resolution within TAT | Ticket |
| Chargeback | The card-network process of reclaiming a disputed card Transaction from the merchant's bank | Reversal |
| Shadow credit | A temporary credit to the Customer while an unauthorised-transaction dispute is investigated | Refund |
| ODR | NPCI's online dispute resolution channel for UPI disputes | |
| Complaint | An expression of dissatisfaction that needs a response; broader than a Dispute | Query |
| Transaction review | A Staff member's request that the risk team examine a Transaction | Flag |

## 8 Data, security and technology

| Term | Meaning | Avoid |
|---|---|---|
| DPDP Act | The Digital Personal Data Protection Act, 2023 | |
| Data Principal | The individual whose personal data is processed | Data subject |
| Data Fiduciary | The party that decides the purpose and means of processing | Data controller |
| Consent Manager | A registered entity through which a Data Principal gives, manages or withdraws consent | |
| DPO | The Data Protection Officer, Kosha's point of contact for privacy matters | |
| Classification | A Document's sensitivity: public, internal, confidential or restricted | Access level |
| CERT-In | The Indian Computer Emergency Response Team, which Kosha must tell of cyber incidents within 6 hours of noticing them or being brought to notice of them | |
| DAKSH | RBI's supervisory platform on which cyber incidents are reported | |
| SIEM | The system that gathers and correlates security logs | |
| MFA | Multi-factor authentication | 2FA (informal) |
| Break-glass account | A sealed emergency administrator account with dual control and logged use | Shared admin |
| Idempotency key | A client-generated unique value that lets a server recognise a retry and avoid a duplicate | Request ID |
| SEV | Kosha's incident severity scale, SEV1 (most severe) to SEV4 | Priority |
| LedgerLens | The AI assistant Staff use to read customer, payment, KYC, AML and policy data within their Role; it confirms before any write | Chatbot |
| DLT | The Distributed Ledger Technology platform on which SMS headers, templates and consents are registered | |

## 9 Governance and resilience

| Term | Meaning | Avoid |
|---|---|---|
| SOP | A Standard Operating Procedure: the step-by-step way a Department does a recurring task | Process doc |
| Policy | A Board- or management-approved statement of rules that SOPs implement | Guideline |
| Document | A controlled artefact with a code, version, owner and effective date | File |
| Department | The unit that owns a Document | Team |
| Effective version | The one version in force; earlier ones are superseded | Latest version |
| ITSC | The IT Strategy Committee of the Board | |
| RTO | Recovery time objective: how soon a service must be back after an outage | |
| RPO | Recovery point objective: how much recent data may be lost | |
| BOD and EOD | Beginning-of-day and end-of-day batch runs of the ledger | |
| Disaster recovery (DR) | Restoring services at a standby site after a disaster | Backup |

## 10 Worked examples and edge cases

### 10.1 Dormant versus inoperative

A savings Account last had a Customer-induced transaction on 10 February 2024. It is **dormant** from 10 February 2025 (12 months) and is flagged for outreach. It becomes **inoperative** after more than 24 months without one, that is from 11 February 2026. An interest credit does not count, because the bank, not the Customer, initiated it. Had a standing instruction run on 1 August 2024, it would have counted and both clocks would have restarted from that date.

### 10.2 Hold, Lien and Freeze

An Account has a ledger balance of ₹20,000. A card authorisation of ₹3,000 creates a Hold, so the available balance is ₹17,000. A court order then places a Lien of ₹5,000. The Lien is a legal claim and is not counted as a Hold, so the available balance is still ₹17,000 by the formula, but no debit may take the ledger balance below ₹5,000. A total Freeze, in contrast, stops every debit and credit whatever the balance. These three are never interchangeable.

### 10.3 The CTR threshold

A cash deposit of exactly ₹10,00,000 is not reportable in a CTR; ₹10,00,001 is. A Customer who deposits ₹6,00,000 on 5 March and ₹5,00,000 on 20 March has made integrally connected deposits of ₹11,00,000 in the month.

### 10.4 Compensation under TAT

A UPI debit made on Monday 1 December 2025 and reversed on Friday 5 December 2025 attracts ₹300 under the failed-transaction rules in RSK-SOP-003, which is ₹100 for each day beyond the deadline.

### 10.5 Re-KYC dates

A Customer rated `high` whose KYC was last refreshed on 10 January 2024 has the next Re-KYC due on 10 January 2026. A `medium` Customer would be due on 10 January 2032 and a `low` Customer on 10 January 2034.

### 10.6 Counting working days

A Customer complaint reaches Kosha on Friday 9 October 2026 and a rule gives 3 working days to reply. Saturday 10 October is the second Saturday and Sunday 11 October is a Sunday, so neither counts. Monday 12 October is day 1, Tuesday 13 October is day 2 and Wednesday 14 October 2026 is day 3, provided none of those days is on the Partner Bank's holiday list. A rule that gives 30 days "from the notice" counts calendar days and says so where it is used.

## 11 Related documents

CORP-GDL-001 (company overview), CMP-SOP-003 (STR and CTR filing), CMP-SOP-004 (due diligence), ONB-SOP-004 (periodic Re-KYC), RSK-SOP-003 (failed-transaction TAT), LGL-POL-004 (grievance redressal), LGL-POL-002 (privacy notice).
