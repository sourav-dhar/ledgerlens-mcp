# CERT-In and RBI Cyber Incident Reporting SOP

| Document control | |
|---|---|
| Document code | RSK-SOP-007 |
| Version | 2.0 |
| Status | Effective |
| Effective date | 2026-08-03 |
| Review due | 2027-08-03 |
| Department | Risk |
| Document type | SOP |
| Owner | Chief Information Security Officer |
| Approver | Chief Risk Officer |
| Classification | Confidential |
| Regulatory references | CERT-In Directions relating to information security practices, procedure, prevention, response and reporting of cyber incidents (No. 20(3)/2022-CERT-In, 28 April 2022) under s.70B(6) of the Information Technology Act, 2000, directions (i) to (iv) and Annexures I and II; CERT-In FAQs of 10 May 2022; Reserve Bank of India (Commercial Banks – Cybersecurity, Technology: Risk, Resilience and Assurance Framework) Directions, 2026 (RBI/DoS/2026-27/410, DoS.CO.CSITEG.4/31.01.015/2026-27, 31 July 2026), para 182 (6 hours on DAKSH); Reserve Bank of India (Commercial Banks – Managing Risks in Outsourcing) Directions, 2025 (RBI/DOR/2025-26/171, 28 November 2025), paras 28 and 56; Digital Personal Data Protection Rules, 2025 (G.S.R. 846(E), 13 November 2025), rule 7 (breach intimation; effective 13 May 2027); Information Technology Act, 2000, s.70B(7) |
| Tags | cert-in, rbi, daksh, six-hour-rule, incident-reporting, logs, ntp, dpdp |

## Revision history

| Version | Date | Summary |
|---|---|---|
| 2.0 | 2026-08-03 | Added the RBI report within 6 hours of detection on DAKSH under the Directions of 31 July 2026, the vendor-detection rule, and the DPDP breach timeline from 13 May 2027. |
| 1.1 | 2023-06-05 | Annual review; RBI reported 'promptly' with no hour limit. |

> Kosha Financial and Nilgiri Bank are fictional. The regulations cited are real; nothing here is legal or compliance advice.

## 1 Purpose

This SOP sets out how Kosha Financial Services Private Limited ("Kosha") reports a cyber incident to CERT-In and to the Reserve Bank of India ("RBI"), who does it, and by when. Both reports have a 6-hour clock. CERT-In's runs from the moment Kosha notices the incident or is brought to notice of it; the RBI's runs from detection (from the Directions of 31 July 2026), including a service provider's own detection. Missing either clock is a regulatory breach that the Chief Information Security Officer reports to the Chief Risk Officer.

## 2 Scope

It covers every cyber incident of a type listed in Annexure I of the CERT-In Directions that affects Kosha's systems, its vendors' systems that serve Kosha, the systems of Nilgiri Bank Limited (the "Partner Bank") that Kosha operates, or data of Kosha's Customers held anywhere. The severity levels are in ENG-RBK-008; the information-security policy is CORP-POL-003.

## 3 Definitions and clocks

| Term | Meaning |
|---|---|
| Noticing | The time any Kosha staff member, system alert or third party first brings the incident to Kosha's notice |
| Detection | The time the incident was first detected by Kosha or, where a service provider detects it, by that provider |
| DAKSH | RBI's supervisory platform on which cyber incidents are reported |
| Regulatory Liaison | The role in ENG-RBK-008 that owns the filings |

| Report | Clock | Starts at | Recipient |
|---|---|---|---|
| CERT-In | **6 hours** | Noticing, or being brought to notice | CERT-In, through its published email, phone or fax and its prescribed format |
| RBI | **6 hours** | Detection (for a provider, the provider's detection) | RBI on DAKSH, with a proactive notification to CERT-In |
| Partner Bank hand-over | **3 hours** (Kosha's internal target) | Detection | Partner Bank's Chief Information Security Officer |
| Personal data breach | Without delay; detailed report within **72 hours** | Awareness; from **13 May 2027** | Affected persons and the Data Protection Board |

## 4 Roles and responsibilities

| Role | Responsibility |
|---|---|
| Any staff member | Escalate a suspected incident at once to the on-call incident commander |
| Incident Commander (ENG-RBK-008) | Stamps noticing and detection times; declares severity |
| Regulatory Liaison | Files with CERT-In and RBI; keeps the filing log |
| Chief Information Security Officer | Decides reportability; is the point of contact for CERT-In |
| Data Protection Officer | Leads the personal-data breach limb |
| Chief Risk Officer | Receives every filing and any missed clock |

## 5 Procedure

### 5.1 Stamp the clocks

1. The first person to see an alert records the time on the incident ticket as **noticing**. The Incident Commander records **detection** separately if it differs (for example an alert that fired earlier than anyone read it).
2. The clocks run from those stamps, not from the severity declaration or from the arrival of the Incident Commander. Neither the CERT-In Directions nor their FAQs contain a holiday, weekend or office-hours exemption.
3. An incident that stayed undetected for weeks is reported within 6 hours of noticing.

### 5.2 Decide reportability

The Chief Information Security Officer decides within 1 hour whether the incident is of an Annexure I type. If in doubt, report. A false positive found after review is recorded with its evidence and no filing is made.

### 5.3 Report to CERT-In

1. Use the CERT-In reporting format on its website and the channels CERT-In publishes; the contact details are on its website and are not repeated here.
2. Report what is known. Complete details are added later within a reasonable time.
3. Designate and keep up to date the Point of Contact required by the Directions. CERT-In's requests go to that person.

### 5.4 Report to RBI

1. File the RBI report on DAKSH within **6 hours of detection** and proactively notify CERT-In.
2. Kosha files on the Partner Bank's behalf where the outsourcing agreement allows. Otherwise the Regulatory Liaison hands the completed report to the Partner Bank's Chief Information Security Officer within **3 hours** so that the Partner Bank can file by hour 6.
3. A breach or leakage of customer information at an outsourced provider is told to the Partner Bank immediately.

### 5.5 Incidents detected by a vendor

The vendor must tell Kosha without undue delay so the bank can report to RBI within 6 hours of **the vendor's detection**. The RBI clock therefore starts at the vendor's detection, while the CERT-In clock starts when Kosha is brought to notice. The vendor's contract (LGL-GDL-007) says so.

### 5.6 Logs, time and contact

1. Enable logs of all ICT systems and keep them securely for a rolling **180 days within Indian jurisdiction**; provide them with incident reports or on CERT-In's order. The CERT-In FAQs allow logs outside India only if they can be produced in reasonable time; Kosha's policy is to keep them in India (CMP-POL-008).
2. Synchronise all system clocks to the NIC or NPL network time protocol (NTP) servers, or to sources traceable to them.
3. The Point of Contact is recorded in Annexure II format and is reviewed quarterly.

### 5.7 Personal-data breach (from 13 May 2027)

From 13 May 2027, a personal data breach is told without delay to each affected person and to the Data Protection Board, with a detailed report within 72 hours (extendable by the Board on written request). The Data Protection Officer leads, using LGL-POL-002.

## 6 Annexure I incident types

The Directions list 20 types. The Kosha mapping:

| Annexure I type | Kosha example |
|---|---|
| Targeted scanning or probing of critical networks | Port scan on the payment gateway |
| Compromise of critical systems or information | Core banking credential theft |
| Unauthorised access to IT systems or data | Staff account used from an unknown host |
| Website defacement or intrusion | Marketing site altered |
| Malicious code (virus, ransomware, cryptominer) | Ransomware on a laptop fleet |
| Attacks on servers and network devices | Database or DNS server attack |
| Identity theft, spoofing and phishing | Phishing campaign using Kosha's name |
| DoS or DDoS | Volumetric attack on the API |
| Data breach | Customer file exposed |
| Data leak | Report mailed in error to an outsider |
| Attacks on digital payment systems | Tampering with the UPI integration |
| Malicious or fake mobile apps | A fake "Kosha" app in an app store |
| Unauthorised access to social media accounts | Takeover of the brand's account |
| Attacks on cloud | Misused cloud key |
| Other Annexure I types (critical infrastructure and SCADA, applications, IoT, big data and blockchain, AI and ML systems) | Assessed by the Chief Information Security Officer |

## 7 Exceptions and edge cases

1. **Noticed at 23:30 on a public holiday.** Both clocks end 6 hours later, at 05:30; no exemption applies.
2. **Detected by a vendor.** RBI clock from the vendor's detection; CERT-In clock from Kosha's notice.
3. **Information is incomplete at hour 5.** File with what is known; add later.
4. **Phishing that abuses Kosha's brand but compromises no Kosha system.** Annexure I lists spoofing and phishing; report anyway.
5. **Ransomware in cloud services outside India.** Report; logs may be abroad only if producible.
6. **Logs older than 180 days.** May be deleted unless a KYC rule, DPDP rule or an investigation needs them.
7. **Non-compliance.** Deliberate non-compliance with a CERT-In direction can attract s.70B(7): imprisonment up to one year, or a fine up to ₹1 lakh, or both.

## 8 Worked examples

**8.1 Holiday night.** A staff member notices exfiltration at 23:30 on Friday 2 October 2026, a public holiday. CERT-In and RBI are both due by **05:30 on Saturday 3 October 2026**. The Partner Bank hand-over is due by 02:30.

**8.2 Vendor-detected.** A cloud vendor detects a breach at 10:00 on Wednesday 12 August 2026 and tells Kosha at 13:00. The RBI report is due by **16:00** (6 hours from the vendor's detection); the CERT-In report by **19:00** (6 hours from Kosha's notice). Kosha has 3 hours left for the RBI report after it hears, so the report goes to the Partner Bank within the hour; the 3-hour hand-over target is already spent on the vendor's side.

**8.3 Detected before declared.** An alert fires at 02:10; the SEV1 is declared at 02:25. Both filings are due by **08:10**, not 08:25.

**8.4 Log retention.** Logs written on 5 January 2026 must be kept at least until 4 July 2026 (180 days), in India.

**8.5 Never-detected incident.** A breach that began in March is noticed on 20 August 2026. The 6 hours run from the noticing on 20 August.

## 9 Records

Keep the incident ticket, both filings with their times, the evidence and the filing log for the period in CMP-POL-006. The filing log is shown to the Audit Committee quarterly.

## 10 Related documents

- ENG-RBK-008 Incident Management Runbook and SEV Levels
- CORP-POL-003 Information Security Policy
- CORP-POL-004 Business Continuity and Disaster Recovery Policy
- RSK-RBK-005 Account Takeover Response Runbook
- RSK-SOP-006 Operational Risk Incident Reporting
- LGL-POL-002 Privacy Notice
- CMP-POL-008 Payment Data Localisation Policy
