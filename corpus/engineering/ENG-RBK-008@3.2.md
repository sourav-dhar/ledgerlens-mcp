# Incident Management Runbook and SEV Levels

| Document control | |
|---|---|
| Document code | ENG-RBK-008 |
| Version | 3.2 |
| Status | Effective |
| Effective date | 2026-08-10 |
| Review due | 2027-08-10 |
| Department | Engineering |
| Document type | Runbook |
| Owner | Head of Site Reliability Engineering |
| Approver | Chief Technology Officer |
| Classification | Internal |
| Regulatory references | Reserve Bank of India (Commercial Banks - Cybersecurity, Technology: Risk, Resilience and Assurance Framework) Directions, 2026 (RBI/DoS/2026-27/410, 31 July 2026), paras 95, 180-183, 187 and 188; CERT-In Directions under section 70B(6) of the Information Technology Act, 2000 (No. 20(3)/2022-CERT-In, 28 April 2022), directions (i) to (iv); Digital Personal Data Protection Act, 2023, and the Digital Personal Data Protection Rules, 2025 (personal-data breach intimation, as the timelines in force require) |
| Tags | incident-management, sev-levels, incident-commander, status-page, cert-in, rbi-daksh, post-incident-review, blameless |

## Revision history

| Version | Date | Summary |
|---|---|---|
| 3.2 | 2026-08-10 | Re-cited to the RBI Directions of 31 July 2026: RBI report within 6 hours of detection on DAKSH; vendor-incident and upgrade rules added; status-page times added. |
| 3.1 | 2026-02-02 | Post-incident review set at 5 working days. |
| 3.0 | 2025-06-23 | SEV matrix rewritten with response and update targets. |

> Kosha Financial and Nilgiri Bank are fictional. The regulations cited are real; nothing here is legal or compliance advice.

## 1 Purpose and triggers

This runbook tells Kosha engineers and managers how to run an incident from the first alert to the post-incident review. It applies to every production service operated by Kosha Financial, including the Public API (ENG-API-001), the apps, the payment integrations with the Partner Bank, and the staff tools. Declare an incident when **any** of these is true: a customer-facing service is down or badly degraded, money or customer data may be lost or exposed, a security alert suggests a compromise, or a supplier tells Kosha that it has been breached. When unsure, declare; a level can be lowered later.

## 2 Roles

| Role | Responsibility |
|---|---|
| Incident Commander (IC) | Owns the incident, sets the level, assigns roles, decides, and is the only person who declares it resolved |
| Operations Lead | Leads the technical diagnosis and fix; reports to the IC |
| Communications Lead | Writes status-page and customer updates; briefs Customer Service Operations and executives |
| Scribe | Keeps the timeline in the incident channel, with each entry in UTC and IST |
| Regulatory Liaison | From Compliance and Operational Risk; owns the RBI and CERT-In filings under RSK-SOP-007 |
| Chief Information Security Officer (CISO) | Leads any security incident and may take the IC role |
| Customer Service lead | Prepares support macros and watches contact volume |

The on-call engineer from Site Reliability Engineering takes the first IC role until relieved. Anyone may declare an incident; the person who does so becomes the IC until another is named.

## 3 SEV levels

### 3.1 The matrix

These levels and targets are Kosha's own conventions; they are not set by any regulator.

| SEV | Definition | Examples | Acknowledge | IC engaged | Executive notice | Updates | Regulatory check |
|---|---|---|---|---|---|---|---|
| SEV1 | Critical: payments or login down for most Customers, confirmed data breach, ransomware, loss of funds | UPI payments failing for all Customers; personal data exfiltrated | 5 min | 15 min | 30 min | Every 30 min | File with RBI and CERT-In within 6 hours of detection |
| SEV2 | Major degradation or partial outage; a security incident that is contained | One payment rail down; webhook deliveries stalled; one Partner Bank integration slow | 15 min | 30 min | 2 hours | Every 60 min | Decide within 1 hour whether it is reportable |
| SEV3 | Minor; a workaround exists | Higher latency in one service | 1 hour | Next working day | None | Daily | Not normally reportable |
| SEV4 | Cosmetic; tracked only | A typo in the docs | Next day | Not needed | None | At closure | None |

The status page (`status.kosha.example`) gets its **first post** within 15 minutes of a SEV1 declaration and within 30 minutes of a SEV2 that customers can see; SEV3 and SEV4 are posted only if customers are affected.

### 3.2 Choosing and changing the level

Choose the highest level whose definition fits. Upgrade at once when the facts change; downgrade only when the IC records why. An upgrade does **not** restart any regulatory clock (section 5), because the clocks run from detection.

## 4 The first hour of a SEV1

| Time | Action | Owner |
|---|---|---|
| T+0 | Alert fires or a person notices; the first person records the **detection time** in the incident channel | Anyone |
| T+5 min | On-call acknowledges, opens the channel and pages the IC | On-call |
| T+10 min | If a cyber incident is possible, page the Regulatory Liaison and the CISO. Do not wait for the SEV level | IC |
| T+15 min | IC engaged; roles assigned; first status-page post | IC, Communications Lead |
| T+30 min | Executives notified; the Chief Technology Officer and, for a security incident, the CISO are briefed | Communications Lead |
| Every 30 min | Status update; the IC checks the regulatory deadline | IC |
| T+4 h | Regulator reports drafted | Regulatory Liaison |
| T+5 h | Reports submitted, one hour inside the 6-hour limit | Regulatory Liaison |

## 5 Regulatory clocks

Every clock runs from **detection or notice**, not from the moment the SEV level is declared and not from the moment an IC is appointed. They run through nights, weekends and holidays.

| Clock | Starts | Deadline | Source |
|---|---|---|---|
| RBI report on the DAKSH platform | Detection of a cyber incident | 6 hours | RBI Directions 2026, para 182 |
| CERT-In report for an Annexure I incident | Noticing it, or being brought to notice | 6 hours | CERT-In direction (ii) |
| ICT logs kept, in India | Rolling | 180 days | CERT-In direction (iv) |
| Clocks synchronised to NIC or NPL time sources | Continuous | Always | CERT-In direction (i) |
| Personal-data breach intimation | As the DPO decides | Per the DPDP Rules timelines in force | DPDP Rules, 2025 |

The RBI Directions also require escalation plans to the Board and senior management and customer communication plans (para 183), containment (para 180), root-cause analysis (para 181), lessons learned (para 187) and participation in cyber drills (para 188). Evidence is kept as an audit trail (para 95). The Regulatory Liaison prepares both reports under RSK-SOP-007; the RBI Directions bind the Partner Bank, so the RBI report is made for the Partner Bank and Kosha supports it under the outsourcing agreement, while the CERT-In Directions bind Kosha directly. Kosha's logs of ICT systems are kept for a rolling 180 days within India and given to CERT-In on request.

## 6 Communications

1. **Status page:** short, factual, no blame, no speculation. State the impact, what is being done and when the next update is due.
2. **Customers:** the Customer Service lead prepares macros (CS-TPL-003); support tiers follow CS-PBK-001 and CS-GDL-002.
3. **Partners:** if the Public API, webhooks or the sandbox are affected, post to the partner banner and email technical contacts. Do not name another partner.
4. **Executives and Board:** the Communications Lead sends executives a short note at each update interval; the Chief Technology Officer decides what goes to the Risk Management Committee.
5. **Regulators:** only the Regulatory Liaison speaks to a regulator.

## 7 Incidents at a vendor

When a supplier tells Kosha that it has been breached, open an incident at once. The Regulatory Liaison asks the vendor **when it detected the incident** and records both that time and the time Kosha was told. Kosha treats the RBI 6-hour limit as running from the vendor's detection and the CERT-In 6-hour limit as running from the time Kosha was told, as RSK-SOP-007 sets out, and files without waiting for the vendor's investigation to finish, stating both timestamps. The IC ends the vendor's access, rotates any shared secret, and checks whether Kosha data held by the vendor is affected.

## 8 Resolution and post-incident review

- The IC declares **resolved** when customer impact has ended and monitoring is clean for 30 minutes (SEV1, SEV2) or at the first quiet check (SEV3).
- A **post-incident review** takes place within **5 working days** for SEV1 and SEV2. The format is blameless: it asks what the system allowed, not who erred. The review document has a summary, impact in numbers, a timeline, contributing factors, what went well, action items with owners and dates, and the regulatory filings with their times.
- Action items are tracked to closure by Site Reliability Engineering; the Head of Operational Risk sees them through RSK-SOP-006.
- When customers or partners were affected, Developer Experience adds an entry to the API Changelog (ENG-GDL-009) in UTC.

## 9 Checklists

**Declaring an incident**

- [ ] Detection time written in the channel
- [ ] Level chosen from section 3.1
- [ ] IC, Operations Lead, Communications Lead and Scribe named
- [ ] Regulatory Liaison paged if a cyber incident is possible
- [ ] Status page post due time noted

**Before resolving**

- [ ] Customer impact ended and monitored for 30 minutes
- [ ] Filings submitted or the reason for none recorded
- [ ] Evidence preserved; log retention confirmed
- [ ] Review date set within 5 working days

## 10 Worked examples and edge cases

### 10.1 Declared at 02:25 for an incident detected at 02:10

On-call sees data being exfiltrated at 02:10 IST and pages the IC, who joins and declares SEV1 at 02:25 IST. The RBI and CERT-In clocks started at 02:10, so both filings are due by **08:10 IST**, not 08:25. The 15 minutes spent finding an IC are already spent. The internal target of T+5 hours means submission by 07:10 IST.

### 10.2 A SEV2 that becomes a SEV1

At 03:00 IST a spike of suspicious logins is rated SEV2 and contained. At 04:30 IST the team finds that funds have moved from three Accounts, and the IC upgrades to SEV1. The clocks for a cyber incident started at 03:00, so the filings are due by **09:00 IST**, and not by 10:30 IST. The executive notice is due 30 minutes after the SEV1 declaration, at 05:00 IST.

### 10.3 A breach at a vendor, reported late

On Friday at 18:40 IST a vendor tells Kosha that its systems were breached; the vendor says it detected the problem on Thursday at 21:00 IST. The RBI 6-hour limit runs from the vendor's detection and ended at 03:00 IST on Friday, so the RBI report is already late. The CERT-In 6-hour limit runs from the time Kosha was brought to notice, 18:40 IST on Friday, and ends at 00:40 IST on Saturday, so that report is still in time. The Regulatory Liaison files both immediately, states both timestamps and the reason for the late RBI report, and does not wait to finish the investigation. Neither filing is delayed because it is a Friday evening.

### 10.4 A 3-hour webhook stall

A bug in the delivery service stops Kosha sending webhooks from 11:00 to 14:00 IST. This is a SEV2: no money is lost and the rail is up, but partners miss `payment.succeeded` events. The Operations Lead fixes the bug and replays the events with their original `webhook-id` values. Partners that keep `webhook-id` values for longer than the whole retry schedule in ENG-GDL-003 (about 75 hours 35 minutes) are safe. The Regulatory Liaison records the decision that the incident is not a reportable cyber incident, and the changelog gets an entry.

### 10.5 A 20-minute DDoS

A distributed denial-of-service attack degrades the app for 20 minutes and no data is lost. The IC rates it SEV2. A DDoS may still be an Annexure I-type incident, so the Regulatory Liaison decides within the hour whether to report, and records the decision either way.

### 10.6 A false positive

An alert at 23:50 IST suggests credential stuffing. At 00:30 IST the team finds a misconfigured test script. There is no filing, but the detection time (23:50 IST), the closure reason and the evidence are kept in the incident record.

### 10.7 A clock that is two minutes out

An application server's clock drifts by two minutes, so its logs do not line up with the gateway's. The logs are poor evidence and the incident timeline is hard to rebuild. Time on all systems must follow the NIC or NPL sources; the Operations Lead corrects the clock and notes the drift in the review.

## 11 Related documents

- RSK-SOP-007 explains how the RBI and CERT-In reports are prepared and filed.
- RSK-RBK-005 covers an account takeover that starts as an incident.
- RSK-SOP-006 covers operational-risk incident reporting.
- CORP-POL-004 sets the business continuity and disaster recovery policy.
- CORP-POL-003 sets the information security policy, including log retention.
- ENG-GDL-009 is where customer-facing incidents are recorded for partners.
