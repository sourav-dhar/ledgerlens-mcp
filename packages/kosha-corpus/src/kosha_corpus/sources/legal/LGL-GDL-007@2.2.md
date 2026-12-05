---
doc_code: LGL-GDL-007
version: "2.2"
review_due: 2027-08-17
regulatory_refs:
  - "Reserve Bank of India (Commercial Banks – Managing Risks in Outsourcing) Directions, 2025 (28 November 2025), paras 4(2), 12, 14-17, 28, 33-34, 36-38, 40-45, 49-57, 62-70"
  - "Reserve Bank of India (Commercial Banks – Cybersecurity, Technology: Risk, Resilience and Assurance Framework) Directions, 2026 (31 July 2026), para 182"
  - "CERT-In Directions under s.70B(6) of the Information Technology Act, 2000 (28 April 2022), direction (ii)"
  - "Digital Personal Data Protection Rules, 2025, r.7"
tags: [vendor, outsourcing, contract, audit, incident-reporting, sub-contracting, exit, tiering]
revision_history:
  - { version: "2.2", date: 2026-08-17, summary: "Added the RBI six-hour report for incidents detected by a service provider (clock runs from the provider's detection) under the 31 July 2026 Directions; vendor notification periods aligned with LGL-TPL-003 (1 h Tier 1, 2 h Tier 2)." }
  - { version: "2.1", date: 2025-12-01, summary: "Re-cited to the consolidated outsourcing Directions of 28 November 2025." }
---

## 1 Purpose and scope

1.1 This guideline sets the clauses that every contract with a vendor must contain, how the vendor's tier decides which clauses apply, and how Kosha handles vendor incidents. It follows the outsourcing Directions that bind Nilgiri Bank Limited ("the Partner Bank") and reach Kosha through the outsourcing agreement.

1.2 It applies to every outsourcing or purchase of services by Kosha, whether the vendor is in India or abroad, a company outside the group or a group company.

1.3 The data processing terms are in LGL-TPL-003. Incident handling after notice is in RSK-SOP-007.

## 2 Materiality and tiering

2.1 **Materiality.** An arrangement is *material* if a disruption could significantly affect the operations, reputation or profitability of Kosha or the Partner Bank (para 14). The assessment is recorded before the contract is signed, by the owning Head and the Chief Risk Officer.

2.2 **Tiers (Kosha's own scheme).**

| Tier | Definition | Examples |
|---|---|---|
| 1 | Material outsourcing, or any vendor running a core system or deciding on customers' money or data | Cloud hosting of the ledger, card processor, V-CIP and KYC tooling, payment gateway |
| 2 | Not material, but handles personal data or has access to Kosha systems | SMS and email providers, analytics, collections agency |
| 3 | No access to personal data or systems | Office supplies, design agency |

2.3 The RBI's prior approval is not needed to outsource, whether the vendor is in India or abroad (para 16). The Partner Bank approves every Tier 1 contract.

2.4 **Not outsourcable.** Kosha shall not outsource core management functions: internal audit, compliance, the **KYC-compliance decision for account opening**, loan sanction, or the investment portfolio (para 15). A vendor may provide a tool; a Kosha official takes the decision (ONB-SOP-002).

2.5 Kosha and the Partner Bank remain responsible for the vendor's acts, including those of direct sales agents (para 17), and for customer grievances (paras 49-52). The vendor's role is stated in product literature (para 50). Written replies to complaints that involve vendors are still due within 30 days (LGL-POL-004).

## 3 Mandatory clauses

3.1 Every contract has: defined, legally vetted terms; prior consent for any sub-contractor (paras 4(2), 34(iv)); confidentiality controls and the vendor's **liability for a breach of confidentiality**, not limited below the loss (para 34(v)); contingency plans; the **Partner Bank's and Kosha's right to audit** through internal and external auditors and agents, and to receive audit reports; the **RBI's right to access records and inspect** the vendor; a termination clause with a minimum period; and confidentiality that survives expiry (paras 33-34).

3.2 **IT outsourcing** adds: data segregation, with clear separation and isolation (para 65); data confidentiality (paras 63-65); the minimum content of paras 68-69; service levels and uptime monitoring (para 70); a vendor not owned or controlled by a director, a key managerial person or an approver of the contract (para 54); and concentration risk management (para 62).

## 4 Clause matrix by tier

| Clause | Tier 1 | Tier 2 | Tier 3 |
|---|---|---|---|
| Legally vetted written contract | Yes | Yes | Yes |
| Data processing agreement (LGL-TPL-003) | Yes | Yes | No |
| Notice of incident to Kosha | **1 hour** from vendor's detection | **2 hours** from vendor's detection | Without undue delay if Kosha could be affected |
| Kosha and Partner Bank audit | On-site and remote | Reports and remote; on-site after an incident | On request |
| RBI access and inspection | Yes | Yes | Not required |
| Data localisation clause | Yes | Yes | No |
| Sub-contracting | Prior written consent | Prior written consent | Notify |
| Liability for confidentiality breach not capped below loss | Yes | Yes | No |
| Continuity and disaster-recovery test | Joint, yearly | Evidence, yearly | No |
| Exit plan and step-in | Tested | Documented | No |
| Annual financial and operational review (para 38) | Yes | Yes | No |
| Board review of records (half-yearly, para 12(1)(v)) | Yes | No | No |

## 5 Monitoring and governance

5.1 The Board reviews the record of material outsourcing **every six months** and receives the Annual Compliance Certificate that goes to the RBI Department of Supervision (para 12(1)(v)-(vi)). A central record of all vendors is updated promptly (para 36) and regular audits are done (para 37). Each vendor has an **annual** financial and operational review (para 38).

5.2 Continuity plans are tested (paras 40-43). On termination, the Partner Bank publicises it and informs the Indian Banks' Association for its caution list (para 44). A group-company vendor works to the same standards as an unrelated one (para 45).

## 6 Vendor incidents and the clocks

6.1 The vendor must tell Kosha at once, in the hours in section 4, on any day. Kosha tells the Partner Bank immediately.

6.2 The clocks that follow. CERT-In's six hours run from the moment Kosha notices the incident or is brought to notice of it; the RBI's six hours run from detection, and for an incident that a vendor detects, from the vendor's own detection:

| Clock | Runs from | Limit |
|---|---|---|
| Report to CERT-In | Kosha noticing, or being brought to notice | 6 hours |
| Report to the RBI of a cyber incident (2026 Directions) | Detection, including a vendor's own detection | 6 hours; for a vendor-detected incident, **from the vendor's detection** |
| Breach of customer information at an outsourced vendor | When it occurs | Partner Bank tells the RBI immediately |
| Detailed report to the Data Protection Board (from 13 May 2027) | Awareness | 72 hours |

6.3 A vendor's own report to Kosha therefore costs Kosha part of its RBI window: every hour the vendor waits is an hour lost.

## 7 Worked examples and edge cases

**7.1 A vendor that reports late.** A Tier 1 vendor detects an incident at 01:00 on Saturday 3 October 2026 and tells Kosha at 05:00. Its 1-hour limit ended at 02:00, so it is **3 hours late**. The RBI's six hours run from 01:00 and end at **07:00**; Kosha has two hours left. CERT-In's six hours run from 05:00 and end at 11:00. The late notice is a contract breach to be recorded in the vendor review.

**7.2 A cloud vendor refuses on-site audits.** A cloud vendor offers only third-party certificates. Kosha may accept reports and remote audit for a routine audit of Tier 2, but cannot give up the right of access of the **RBI**, and for a Tier 1 vendor the audit right of Kosha and the Partner Bank is needed too. Without those rights the contract is not signed; the General Counsel and Chief Risk Officer decide on an alternative vendor.

**7.3 Liability cap.** A vendor asks to cap liability at the annual fee of ₹12 lakh. If a breach of confidentiality would cost more than that, the cap is not accepted for that liability; a cap may stay on other claims.

**7.4 A vendor sub-contracts.** The vendor adds a sub-contractor without telling Kosha. This is a breach: prior consent is needed. Kosha can require removal and review the vendor.

**7.5 Vendor hosts abroad.** Hosting abroad is permitted if supervision is not impeded (para 17(ii)). Payment-system data and digital-lending data still have to stay in India (CMP-POL-008).

**7.6 KYC decision by vendor.** A V-CIP vendor proposes to approve onboarding itself. This is not allowed (para 15); the vendor flags and a Kosha official decides.

**7.7 Related owner.** A proposed IT vendor is controlled by a director of Kosha. It cannot be engaged: an IT vendor must not be owned or controlled by a director, a key managerial person or an approver of the contract (para 54).

**7.8 Insolvency.** A Tier 1 vendor becomes insolvent. Kosha uses its step-in and exit rights and the tested exit plan.

## 8 Related documents

- LGL-TPL-003 Data Processing Agreement Template
- RSK-SOP-007 CERT-In and RBI Cyber Incident Reporting SOP
- CMP-POL-008 Payment Data Localisation Policy
- CORP-POL-004 Business Continuity and Disaster Recovery Policy
