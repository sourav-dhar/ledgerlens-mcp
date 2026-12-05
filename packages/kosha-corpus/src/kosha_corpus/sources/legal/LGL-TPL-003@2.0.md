---
doc_code: LGL-TPL-003
version: "2.0"
review_due: 2027-11-20
regulatory_refs:
  - "Digital Personal Data Protection Act, 2023, s.8(1), 8(2), 8(5), 8(6), 8(7)"
  - "Digital Personal Data Protection Rules, 2025, rr.6, 7, 8(3), 13(4), 15"
  - "CERT-In Directions under s.70B(6) of the Information Technology Act, 2000 (28 April 2022), directions (i), (ii), (iv); CERT-In FAQs (10 May 2022) Q35, Q36"
  - "Reserve Bank of India Master Direction on Outsourcing of Information Technology Services (10 April 2023)"
  - "Reserve Bank of India, Guidelines on Managing Risks and Code of Conduct in Outsourcing of Financial Services by Banks (3 November 2006)"
  - "Reserve Bank of India, Storage of Payment System Data (6 April 2018)"
  - "Reserve Bank of India (Digital Lending) Directions, 2025, para 13"
tags: [dpa, data-processing, processor, breach-notification, sub-processor, localisation, audit]
revision_history:
  - { version: "2.0", date: 2025-11-20, summary: "Rebuilt for the Digital Personal Data Protection Rules, 2025: security safeguards, one-year log retention, breach notification in hours, sub-processor consent and data localisation clauses." }
  - { version: "1.2", date: 2024-05-20, summary: "Added the audit and inspection clause for the Partner Bank and the RBI." }
---

## 1 How to use this template

1.1 Use this template for every processor that handles personal data for Kosha. Fill each field in square brackets. Delete a bracket only if the General Counsel agrees. Do not weaken a clause marked **Mandatory**.

1.2 The vendor tier (LGL-GDL-007) sets some defaults. Tier 1 and Tier 2 vendors use clause 4 in full.

## 2 Parties and definitions

2.1 This agreement is made on [Agreement date] between **Kosha Financial Services Private Limited**, registered office [Registered office, Bengaluru] ("Kosha", the Data Fiduciary) and **[Processor name]**, registered office [Processor registered address] ("the Processor"). Nilgiri Bank Limited ("the Partner Bank") is a third-party beneficiary of clauses 8 and 10.

2.2 The Processor is a [Tier 1 / Tier 2 / Tier 3] vendor under LGL-GDL-007. The services are [Description of services]. The personal data, the Data Principals, the purposes and the duration are in Annex A.

2.3 "Personal data breach" means any unauthorised processing or accidental disclosure, acquisition, sharing, use, alteration, destruction or loss of access to personal data that compromises its confidentiality, integrity or availability. A "Cyber incident" is any event of the types listed in the CERT-In Directions.

## 3 Processing instructions (Mandatory)

3.1 The Processor handles personal data only on Kosha's documented instructions, only for the purposes in Annex A and only under this written contract. Kosha stays responsible to Data Principals irrespective of any agreement to the contrary.

3.2 The Processor shall not use the data for its own purposes, combine it with other data, or disclose it except to a sub-processor approved under clause 5.

## 4 Security safeguards and incident notification (Mandatory)

4.1 **Safeguards.** The Processor shall maintain reasonable security safeguards, at least: encryption, obfuscation, masking or virtual tokens; access control on a need-to-know basis; logging, monitoring and review of access; and backups sufficient for continued processing. The Processor shall keep logs and personal data needed to detect unauthorised access for at least [1 year] from the date of the log (DPDP Rules, r.6 and 8(3)), and shall keep system logs for a rolling **180 days** within India (CERT-In direction (iv)). Clocks shall be synchronised with the NIC or NPL network time servers.

4.2 **Notice to Kosha.** The Processor shall tell Kosha of any personal data breach or cyber incident **without undue delay and in any case within [1 hour for Tier 1 / 2 hours for Tier 2] of detection**, at all hours on every day, including Sundays and bank holidays. The notice goes to [Kosha incident contact: the 24x7 on-call route in ENG-RBK-008] and to [Processor incident contact]. It shall say what is known and be completed later; incomplete information is not a reason to wait.

4.3 **Why hours.** Kosha's own clocks run in parallel:

| Clock | Runs from | Limit |
|---|---|---|
| Report to CERT-In | Kosha noticing, or being brought to notice | **6 hours** |
| Notice to each affected Data Principal | Awareness of the breach | Without delay |
| Detailed report to the Data Protection Board (from 13 May 2027) | Awareness | **72 hours** (extendable by the Board on written request) |
| Report to the RBI by the Partner Bank | As the RBI notifies from time to time; where its clock runs from detection, the Processor's own detection counts | [As notified] |

4.4 The Processor shall give Kosha the facts it needs for these reports: nature, extent and timing, likely consequences, steps taken and a contact (DPDP Rules, r.7).

## 5 Sub-processors (Mandatory)

5.1 The Processor shall not appoint or change a sub-processor without Kosha's **prior written consent**. Approved sub-processors at the date of signing: [Sub-processor name; service; country].

5.2 The Processor shall bind each sub-processor to the same obligations, including clauses 4, 6, 8 and 10, and stays liable for it.

5.3 A sub-processor outside India needs consent under clause 6 as well.

## 6 Data location (Mandatory)

6.1 Hosting locations: [Primary location, India] and [Secondary location, India].

6.2 **Payment data.** End-to-end payment system data is stored only in India, in line with the RBI's storage directions of 6 April 2018 (CMP-POL-008). Processing abroad is allowed only as that policy permits, with data deleted abroad and brought back to India within the time stated there.

6.3 **Digital lending data.** Data of borrowers of loans distributed under LGL-GDL-008 is stored only on servers in India. If it is processed abroad, it is deleted there and returned within **24 hours**.

6.4 **Logs.** The CERT-In logs may be kept outside India only if they can be produced to CERT-In within a reasonable time. Logs of financial transactions of services offered in India are kept in Indian jurisdiction.

6.5 **Cross-border transfer.** Any other transfer abroad is subject to the conditions the Central Government sets (DPDP Rules, r.15). If Kosha is designated a Significant Data Fiduciary, localisation of the specified data applies (r.13(4)).

## 7 Rights and assistance

The Processor shall help Kosha respond to a request of a Data Principal (access, correction, erasure, nomination, grievance) within [5 working days] of Kosha's request, so that Kosha can meet its own commitment to reply within 30 days (LGL-POL-002).

## 8 Audit and inspection (Mandatory)

8.1 Kosha, the Partner Bank and their internal and external auditors and agents may audit the Processor's systems, records and premises used for the services on [10 working days'] notice, or without notice after an incident, and shall receive audit reports.

8.2 The **Reserve Bank of India** may access the Processor's records on the services and **inspect** the Processor. This right cannot be waived and needs no notice.

8.3 [For a cloud Processor: independent third-party audit reports and certifications may be used for routine audits, but they do not replace clauses 8.1 or 8.2.]

## 9 Business continuity, exit and termination

The Processor shall keep and test a continuity plan, support an exit plan, and keep its obligations of confidentiality after the agreement ends. The minimum term is [Term] and the notice of termination is [Notice period]. On insolvency of the Processor Kosha may step in or move the service.

## 10 Return and deletion (Mandatory)

10.1 When Kosha withdraws consent, the purpose is served, or the agreement ends, the Processor shall at Kosha's choice return the personal data in [format] and erase it, with a written confirmation, within [30 days], unless the law requires it to retain the data (DPDP Act, s.8(7)).

10.2 Logs that the Rules require to be kept for one year are kept for that period and then erased.

## 11 Liability

The Processor is liable for a breach of confidentiality or security by it or its sub-processors. Liability for such a breach is not capped below [the loss caused by the breach]. Other liability is capped at [Liability cap, ₹].

## 12 Governing law

The agreement is governed by Indian law; the courts at [City] have jurisdiction. [Arbitration clause if agreed with the General Counsel.]

## 13 Annex A: fields

| Field | Entry |
|---|---|
| Categories of personal data | [e.g. identity, contact, transaction] |
| Categories of Data Principals | [e.g. Customers, prospects] |
| Purposes | [Purpose, tied to the Privacy Notice, LGL-POL-002] |
| Duration of processing | [Term] |
| Retention after termination | [Return then erase within 30 days] |
| Sub-processors | [List] |

## 14 Worked examples and edge cases

**14.1 Breach found on a Sunday.** The Processor, a Tier 1 vendor, detects a breach at 03:10 on Sunday 16 May 2027. Clause 4.2 requires notice by 04:10. Kosha is brought to notice at 04:10, so the CERT-In report is due by 10:10 on the same Sunday, and the detailed report to the Data Protection Board by 04:10 on Wednesday 19 May. No weekend or holiday extension applies. If the Processor had waited until Monday 09:00, it would be in breach of clause 4.2 by 28 hours and 50 minutes, and any regulatory clock that runs from the Processor's own detection would already have expired.

**14.2 Late notice, clock from noticing.** A Tier 1 Processor detects at 22:00 on Saturday and tells Kosha at 02:00 on Sunday. CERT-In's six hours run from when Kosha is brought to notice (02:00) and end at 08:00. The Processor's Tier 1 limit of one hour ended at 23:00, so it has missed its notification period by three hours, which is a contractual breach.

**14.3 Sub-processor outside India.** A Tier 2 Processor wants to use an analytics sub-processor in another country. Without Kosha's written consent it is prohibited. Kosha consents only if the data is not payment-system data or digital lending data that has to stay in India, the transfer meets r.15, and clauses 4, 8 and 10 flow down. Masked analytics data may qualify.

**14.4 Logs and erasure.** Kosha withdraws a purpose on 1 June 2027. The Processor erases the personal data within 30 days, by 1 July 2027. The access log it holds for 1 June 2027 stays until 1 June 2028.

**14.5 Cloud Processor refuses on-site audit.** Clause 8.3 lets Kosha accept third-party reports for routine audits, but the RBI's right in 8.2 is not negotiable. If the Processor refuses it, do not sign; escalate to the General Counsel.

## 15 Related documents

- LGL-GDL-007 Vendor Contract Standards
- RSK-SOP-007 CERT-In and RBI Cyber Incident Reporting SOP; ENG-RBK-008 Incident Management Runbook and SEV Levels
- CMP-POL-008 Payment Data Localisation Policy
