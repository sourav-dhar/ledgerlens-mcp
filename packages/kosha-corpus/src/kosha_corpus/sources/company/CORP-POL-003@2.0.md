---
doc_code: CORP-POL-003
version: "2.0"
review_due: 2027-09-01
regulatory_refs:
  - "Reserve Bank of India (Commercial Banks – Cybersecurity, Technology: Risk, Resilience and Assurance Framework) Directions, 2026 (31 July 2026), paras 7-8, 15, 17-18, 23, 27-28, 93-97, 140, 151-155, 161, 182, 203-204"
  - "CERT-In Directions under section 70B(6) of the Information Technology Act, 2000, No. 20(3)/2022-CERT-In (28 April 2022)"
  - "ISO/IEC 27001:2022, Annex A (four control themes)"
  - "Digital Personal Data Protection Act, 2023"
tags: [information-security, iso-27001, access-control, encryption, logging, vulnerability-management, ciso, incident-reporting]
revision_history:
  - { version: "2.0", date: 2026-09-01, summary: "Re-cited to the 2026 Cybersecurity, Technology: Risk, Resilience and Assurance Framework Directions. Vulnerability assessment moved from every 12 months to every 6 months; the CISO now reports to the Chief Executive Officer and not to the Chief Technology Officer; the Information Security Committee is headed from the risk vertical instead of by the Chief Technology Officer; RBI incident reports due within 6 hours of detection." }
  - { version: "1.0", date: 2024-01-15, summary: "First issue, under the Master Direction on IT Governance, Risk, Controls and Assurance Practices (2023)." }
---

## 1 Purpose

This policy sets the rules by which Kosha Financial Services Private Limited ("Kosha") protects the confidentiality, integrity and availability of information, including Customer data held for Nilgiri Bank Limited ("the Partner Bank"). It is the information security policy that the Board of Directors approves and reviews at least once a year. Kosha's Cybersecurity Policy is a separate document (see CORP-POL-007) and is not a chapter of this one.

## 2 Scope

The policy applies to every Kosha employee, contractor, intern and vendor staff member who uses a Kosha system, and to every system, application, cloud service, device and data store that Kosha builds or operates. Systems that the Partner Bank alone operates are governed by the Partner Bank's policy; Kosha's obligations toward them come from the outsourcing agreement.

## 3 Governance

### 3.1 Board and committees

| Body | Duty under this policy | Cadence |
|---|---|---|
| Board of Directors | Approves this policy and every material amendment | Annual review |
| IT Strategy Committee (ITSC) | At least 3 directors; the Chairperson is an independent director with at least 7 years of experience managing information systems or leading technology or cybersecurity initiatives. Reviews the policy, test results and closure status | At least quarterly |
| IT Steering Committee | Senior management; oversees delivery and risk treatment | At least quarterly |
| Information Security Committee (ISC) | Reports to the ITSC; headed from the risk management vertical (the Chief Risk Officer), not from technology | Monthly |

The RBI Directions (para 23) place the ISC under the risk vertical so that the owner of the technology is not also the judge of its security.

### 3.2 The Chief Information Security Officer

The Chief Information Security Officer (CISO) reports to the Chief Executive Officer. The CISO shall have no reporting line to the Chief Technology Officer (the head of the IT function), shall carry no business or revenue target, and is a permanent invitee to the ITSC and the IT Steering Committee. The CISO runs the Security Operations Centre, which monitors 24x7 and correlates events in a SIEM.

If the CISO is absent, a named deputy acts. The deputy also reports to the Chief Executive Officer for the period of cover. The interim line is recorded in writing on the first day of cover; it is never the Chief Technology Officer.

## 4 Control framework

Kosha maps each control in its register to one of the four themes of ISO/IEC 27001:2022 Annex A. The number of controls in each theme is as published in the standard and is not repeated here.

| Theme | Kosha examples |
|---|---|
| Organisational | This policy, supplier reviews, threat intelligence, asset inventory |
| People | Screening, awareness training, disciplinary process |
| Physical | Office access cards, clear desk, device disposal |
| Technological | MFA, encryption, logging, vulnerability management, secure development |

The 2013 edition of the standard is not used for any Kosha mapping or certificate.

## 5 Policy statements

### 5.1 Access control

1. Access is granted by role on a need-to-know basis and approved by the data owner. LedgerLens reads only what the staff member's role allows and asks for confirmation before any write.
2. Multi-factor authentication is mandatory for every interactive login to a production, administrative or Customer-data system.
3. Leavers lose all access by the end of their last working day. Movers lose the old role's access within 5 working days.
4. Privileged access is reviewed every quarter; all other access every 6 months.

### 5.2 Shared and privileged accounts

Shared accounts are prohibited. Every human action in a production system is attributable to one named identity. Administrative rights are granted just-in-time for up to 4 hours. Two sealed break-glass accounts exist for outages in which the normal identity system is unavailable; each use needs two people, is logged, and is followed by a password change within 24 hours and a review by the CISO on the next working day.

### 5.3 Encryption and key management

1. Data in transit uses TLS 1.2 or later; deprecated protocols and cipher suites are disabled on every customer-facing endpoint (RBI para 140 forbids deprecated or demonstrably weak algorithms).
2. Data at rest is encrypted with AES-256. Keys are held in a key management service under Kosha's control and rotated at least once every 12 months.
3. Aadhaar is stored only as a vault token plus the last 4 digits; PAN only as a KMS-encrypted token plus the last 4 digits. Full values are shown only to a caller holding the `kyc:pii` scope.
4. A vendor never holds the only copy of a key to Kosha's data or logs.

### 5.4 Logging and time

1. Logs of all ICT systems are kept for a rolling 180 days within India, as the CERT-In Directions require, and never in a SIEM or archive hosted outside India.
2. Audit logs carry enough detail for forensics and non-repudiation: who, what, when, from where, and the outcome (RBI paras 93-97).
3. System clocks synchronise to the NTP servers of the National Informatics Centre or the National Physical Laboratory, or to a source traceable to them.
4. Security logs are read-only to the people whose actions they record.

### 5.5 Vulnerability management and testing

| Activity | Scope | Frequency |
|---|---|---|
| Vulnerability assessment (VA) | Critical systems and internet-facing (DMZ) customer-interface systems | At least every 6 months |
| Penetration test (PT) | The same systems | At least every 12 months |
| Closure status to ITSC and ISC | All open findings | Quarterly |

Testers are independent of the team that built the system. A PT may run in a test environment only if its versions and configuration match production and the ISC has approved each deviation in writing (RBI para 152).

Remediation targets (Kosha's own standard, counted from the day the finding is confirmed):

| Severity | Internet-facing | Internal only |
|---|---|---|
| Critical (CVSS 9.0 and above) | 72 hours | 7 days |
| High (7.0 to 8.9) | 15 days | 30 days |
| Medium (4.0 to 6.9) | 60 days | 90 days |
| Low (below 4.0) | Next scheduled release | 180 days |

### 5.6 Secure change and release

A release is blocked while a Critical finding is open in a component it changes or depends on. The CISO may grant a written exception under section 7.

### 5.7 Awareness training

Every new recruit, including contractors and interns with Customer-data access, completes the information security module before Customer-data access is enabled and in any case within 10 working days of joining. All staff repeat it every year. Directors receive annual Board-level training.

### 5.8 Third parties

Every vendor is tiered and assessed before onboarding, and its contract carries the clauses in LGL-GDL-007. A vendor that detects an incident must tell Kosha within the contractual number of hours. The CERT-In clock starts when Kosha notices the incident or is brought to notice of it; the RBI clock starts at detection, including the vendor's detection. A prompt vendor notice therefore protects both deadlines.

### 5.9 Classification and handling

Documents and data carry one of four classes: public, internal, confidential or restricted. Restricted material is shared only by name, never by a link open to the company. Customer data is at least confidential.

## 6 Incident reporting

| Report | To | Deadline | Clock starts |
|---|---|---|---|
| Cyber incident | CERT-In | 6 hours | Kosha notices the incident or is brought to notice of it |
| Cyber incident | RBI, through DAKSH | 6 hours | Detection, including detection by a vendor (RBI para 182) |
| Internal escalation | CISO | 1 hour | First suspicion |

The procedure is in RSK-SOP-007; severity levels and the incident commander are in ENG-RBK-008.

## 7 Exceptions

Only the CISO may grant an exception, in writing, with the compensating controls, an owner and an expiry date of no more than 14 days for a vulnerability or 90 days for any other control. An exception that touches Customer data also needs the Data Protection Officer's sign-off. The ISC sees every open exception monthly.

## 8 Worked examples and edge cases

### 8.1 A Critical vulnerability found the day before a release

On Wednesday 11 November 2026 at 15:00 IST a scan finds a Critical flaw (CVSS 9.8) in an open-source library that the payments service uses; the release is planned for Thursday 12 November. The service is internet-facing, so the fix is due within 72 hours, by 15:00 on Saturday 14 November. The release is held, because a Critical finding is open in a dependency it ships (section 5.6). If the team can upgrade the library and pass regression by 12:00 on 12 November, the release proceeds. If it cannot, the CISO may allow the release to go with a WAF rule as compensating control; the exception lapses after 14 days (26 November 2026) and is reported to the ISC at its next sitting.

### 8.2 A shared administrator account

Four site reliability engineers share one cloud administrator login. This is prohibited by section 5.2. Each engineer receives a named identity with just-in-time elevation; the shared login is disabled and its password rotated. If a software-as-a-service tool supports only one administrator login, the CISO may approve a vaulted credential with a named custodian and session recording, as a 90-day exception.

### 8.3 Reporting clocks

An engineer notices a data exposure at 14:20 IST on Friday 6 November 2026. The CERT-In and RBI reports are both due by 20:20 IST the same day; weekends and holidays do not stop the clock. If a vendor had detected the exposure at 11:00 and told Kosha only at 14:20, the RBI clock would have started at 11:00 and the RBI report would be due by 17:00, while the CERT-In clock would still have started at 14:20 and its report would be due by 20:20.

### 8.4 Penetration test in the test environment

A PT of the app gateway ran in staging, which runs one minor version behind production. It counts toward the 12-month requirement only if the ISC approved the difference in writing before the test. Otherwise the PT is repeated on production or a matching environment.

### 8.5 Log retention date

A log line written on 3 June 2026 must be kept until 30 November 2026 (180 days) and may be deleted from 1 December 2026, unless a record-retention rule or a law-enforcement hold in CMP-POL-006 keeps it longer.

### 8.6 Vulnerability assessment calendar

The last VA of the payments systems finished on 20 March 2026. The next is due by 20 September 2026, 6 months later. The last PT finished on 20 March 2026, so the next is due by 20 March 2027.

## 9 Breach of this policy

A breach is reported to the CISO and handled under the discipline process in CORP-POL-002. A deliberate breach that exposes Customer data may end in dismissal and a report to the Partner Bank.

## 10 Review

The Board reviews this policy at least once every 12 months. The ITSC may review it on the Board's behalf, but material amendments return to the Board. A policy last reviewed 14 months ago is overdue.

## 11 Related documents

CORP-POL-004 (business continuity), CORP-POL-007 (policy register), CMP-POL-006 (record retention), CMP-POL-008 (payment data localisation), RSK-SOP-007 (incident reporting), LGL-GDL-007 (vendor contracts), CORP-GDL-005 (handbook).

## 12 Regulatory references

RBI Cybersecurity, Technology: Risk, Resilience and Assurance Framework Directions, 2026; CERT-In Directions of 28 April 2022 (log retention, NTP, 6-hour reporting); ISO/IEC 27001:2022; Digital Personal Data Protection Act, 2023.
