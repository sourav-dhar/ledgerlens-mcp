---
doc_code: CMP-POL-008
version: "1.2"
review_due: 2026-11-04
regulatory_refs:
  - "Reserve Bank of India, Storage of Payment System Data (RBI/2017-18/153, DPSS.CO.OD No.2785/06.08.005/2017-2018, 6 April 2018), para 2"
  - "Reserve Bank of India, FAQs on Storage of Payment System Data, Q1, Q3-Q9"
  - "Payment and Settlement Systems Act, 2007, s.10(2) read with s.18"
tags: [data-localisation, payment-data, cross-border, system-audit, vendors, cloud]
revision_history:
  - { version: "1.2", date: 2024-11-04, summary: "Added the rule on vendor logs that contain card data and the approval route for analytics on masked data." }
  - { version: "1.1", date: 2023-03-13, summary: "Added the foreign-leg and one-business-day processing rules from RBI's FAQs." }
  - { version: "1.0", date: 2021-09-01, summary: "First issue." }
---

## 1 Purpose

This policy ensures that the payment data Kosha creates, carries or processes for the Partner Bank is stored only in India, as Reserve Bank of India ("RBI") requires. It tells engineers, vendor managers and analysts what may be stored or processed outside India, for how long, and who approves exceptions.

## 2 Scope

The RBI circular on Storage of Payment System Data, dated 6 April 2018 (the "circular"), applies to authorised payment system providers and also reaches banks as operators or participants and the third parties in the chain: system participants, service providers, intermediaries, payment gateways and third-party vendors. Responsibility sits with the authorised or approved entity, here the Partner Bank, and the Partner Bank passes it to Kosha through the outsourcing agreement. A breach by a subcontractor, for instance a payment gateway, is therefore Kosha's and the Partner Bank's breach, not the subcontractor's alone. The circular is issued under section 10(2) read with section 18 of the Payment and Settlement Systems Act, 2007.

Do not confuse this circular with a different RBI circular of the same date, 6 April 2018, which the Supreme Court set aside on 4 March 2020 (*Internet and Mobile Association of India v. Reserve Bank of India*, W.P.(C) 528 of 2018). The circular on storage of payment system data is not that circular and remains the instruction Kosha follows.

## 3 Policy statements

### 3.1 The core rule

The entire data relating to payment systems operated by Kosha or the Partner Bank is stored **in a system only in India**. This includes the full end-to-end transaction details and information collected, carried or processed as part of the message or the payment instruction (circular para 2(i)).

### 3.2 What counts as payment data

| Category | Examples |
|---|---|
| Customer data | name, mobile number, email address, Aadhaar number, PAN |
| Payment-sensitive data | Customer and beneficiary account details |
| Payment credentials | OTP, PIN, passwords |
| Transaction data | originating and destination system information, reference, timestamp, amount |

(FAQ Q3.) The fields that staff tools, the CRM and support systems display are payment data. A tool that logs them outside India breaches this policy.

### 3.3 Foreign leg and processing abroad

| Situation | Rule |
|---|---|
| Foreign leg of a transaction | The data for the foreign leg may also be stored in the foreign country if required (circular para 2(i)) |
| Cross-border transaction | A copy of the domestic component may also be stored abroad; the Indian copy remains the primary one (FAQ Q4) |
| Processing abroad | Allowed, but the data must be deleted abroad and brought back to India **not later than one business day or 24 hours from payment processing, whichever is earlier** (FAQ Q5); Kosha reads a business day as a working day (working day as defined in CORP-GDL-006) |
| Post-processing activity such as settlement abroad | Must be near real time, and the data stored only in India (FAQ Q5) |
| Chargebacks, adjustments, reconciliation | Access the data from the India-hosted system; no retention abroad (FAQ Q5-Q6) |
| Sharing with an overseas regulator | Needs RBI's prior approval (FAQ Q7) |

### 3.4 System audit

The circular required a System Audit Report by a CERT-In empanelled auditor, approved by the Board, by 31 December 2018, and a compliance report to RBI by 15 October 2018. Kosha does not treat these as one-off: the Chief Information Security Officer commissions the audit from a CERT-In empanelled auditor every year as Kosha policy, and the Chief Compliance Officer places the report before the Partner Bank's Board.

### 3.5 Vendors and cloud

1. No vendor may store or log payment data outside India. The vendor contract carries a clause to this effect and a right to audit it (LGL-GDL-007).
2. Regions are chosen in India. A vendor with only a foreign region is not used for payment data, and the same applies to subprocessors.
3. Vendors that hold card data in logs must mask it at source and store the full value only in India.

### 3.6 Analytics on masked data

The FAQs do not address masked or de-identified data. Until RBI says otherwise, Kosha treats it as payment data. Analytics outside India may use only data that identifies no Customer and cannot be re-linked to one, approved in advance by the Chief Compliance Officer and the Data Protection Officer, and logged. This is Kosha's policy, not an RBI rule.

## 4 Roles

| Role | Duty |
|---|---|
| Chief Compliance Officer | Owns this policy; approves exceptions |
| Chief Information Security Officer | Hosting location controls; annual system audit; incident handling |
| Head of Platform Engineering | Keeps stores, logs and backups in India |
| Head of Site Reliability Engineering | Region checks in deployments |
| Data Protection Officer | Consulted on masked-data analytics |

### 4.1 Exceptions

No exception allows payment data to be stored outside India, because the rule is RBI's. What the Chief Compliance Officer may approve is narrower: a foreign-leg copy (§3.3), a short processing window abroad within the one-business-day or 24-hour limit, or an analytics use of data that identifies nobody (§3.6). Every approval is written, names the data and the system, has an end date no more than 12 months away, and is entered in the exceptions register that the Chief Information Security Officer reviews each quarter.

## 5 Edge cases and worked examples

1. **Card network processes in Singapore.** A card transaction is processed in Singapore at 22:00 IST on Friday 8 November 2024. The data must be deleted abroad and brought back to India not later than one business day or 24 hours from processing, whichever is earlier. Saturday 9 November 2024 is a second Saturday, so one business day would not run out until Monday 11 November; 24 hours expires first: the data is back in India by 22:00 IST on Saturday 9 November 2024.
2. **A vendor logs card data in a foreign region.** A fraud-scoring vendor's debug log in a Frankfurt region holds PAN and masked card numbers with names. That is payment data stored outside India and a breach of the circular (FAQ Q3). The vendor stops logging, deletes the foreign copy, confirms in writing, and the CISO assesses the incident under RSK-SOP-007. The vendor is recorded as non-compliant under LGL-GDL-007 until audited.
3. **Chargeback team abroad.** A card scheme's chargeback analyst needs a transaction history. Access is given through an India-hosted system. No extract is stored abroad.
4. **A foreign regulator asks for data.** A foreign supervisor requests customer transaction data for a cross-border wire. The Chief Compliance Officer asks RBI for approval first; no data leaves before that.
5. **Overnight settlement abroad.** A settlement file is processed abroad as a daily batch on the next day. Post-processing activity must be near real time, so a next-day batch is not acceptable.
6. **Subcontractor breach.** A payment gateway's subcontractor keeps a backup in another country. The responsibility is the authorised entity's (Partner Bank's) and so Kosha's under the outsourcing agreement.
7. **Analytics on masked data.** A data scientist wants to train a fraud model in a foreign cloud on 90 days of transaction counts with customer names removed but a hashed PAN kept as a join key. A hashed PAN can be linked back to a person, so the data is not de-identified and stays inside India. The same scientist may use 90 days of counts with no identifier and no way to re-link, once the Chief Compliance Officer and the Data Protection Officer approve in writing and the use is logged.

## 6 Breach

A confirmed breach is reported to the Chief Compliance Officer within one working day (working day as defined in CORP-GDL-006) and handled under RSK-SOP-006 or RSK-SOP-007 as appropriate. The Partner Bank informs RBI as the supervisor decides.

## 7 Review

This policy is reviewed every two years; the next review is due on 4 November 2026. The policy stays in force until the Board of Directors approves a successor.

## 8 Related documents

CMP-POL-001, CMP-POL-006, LGL-GDL-007, LGL-POL-002, RSK-SOP-006, RSK-SOP-007, CORP-POL-003.
