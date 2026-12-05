# Onboarding Rejection Handling

| Document control | |
|---|---|
| Document code | ONB-SOP-008 |
| Version | 2.0 |
| Status | Effective |
| Effective date | 2025-09-01 |
| Review due | 2027-03-01 |
| Department | Onboarding |
| Document type | SOP |
| Owner | Head of Onboarding Operations |
| Approver | Chief Compliance Officer |
| Classification | Internal |
| Regulatory references | Master Direction – Know Your Customer (KYC) Direction, 2016 (DBR.AML.BC.No.81/14.01.001/2015-16, 25 February 2016), para 11 (Customer Acceptance Policy), as amended on 14 August 2025; Reserve Bank of India, KYC (2nd Amendment) Directions, 2025 (RBI/2025-26/75, 14 August 2025): no rejection without application of mind; reasons to be recorded; Master Direction – Know Your Customer (KYC) Direction, 2016, para 18 (V-CIP) and para 16 (customer due diligence); Reserve Bank of India, FAQs on Master Direction on KYC (9 June 2025), Q34 (rejection is not automated and is reviewed by an authorised official); Prevention of Money-laundering Act, 2002, s.12(1)(b) and s.12(2); Prevention of Money-laundering (Maintenance of Records) Rules, 2005, r.2(1)(g), r.2(1)(h) and r.8(6) |
| Tags | rejection, application-of-mind, customer-acceptance, tipping-off, sanctions, forged-documents, str-consideration, reason-codes |

> Kosha Financial and Nilgiri Bank are fictional. The regulations cited are real; nothing here is legal or compliance advice.

## Revision history

| Version | Date | Summary |
|---|---|---|
| 2.0 | 2025-09-01 | Applied the 14 August 2025 amendment: no rejection without application of mind, reasons recorded by the officer, automated rejection withdrawn. |
| 1.2 | 2024-05-20 | Added reason codes R1 to R6. |
| 1.0 | 2022-01-24 | First issue. |

## 1 Purpose

This SOP governs how Kosha Financial Services Private Limited ("Kosha") rejects an application to open an Account or to refresh KYC: who may decide, what must be recorded, what the applicant is told, when an applicant may apply again, and when a rejection must lead to consideration of a Suspicious Transaction Report (STR). The central rule, in force since 14 August 2025, is that no application is rejected without application of mind.

## 2 Scope

It applies to every rejection on every path in ONB-SOP-001 and ONB-SOP-002, to refresh cases under ONB-SOP-004, and to applications for guardian-led accounts under ONB-SOP-009. A withdrawal by the applicant is not a rejection. A paused application (for example a PAN with status `not_aadhaar_linked`) is not a rejection.

## 3 Definitions

| Term | Meaning |
|---|---|
| Rejection | A decision that Kosha will not open the Account or complete the refresh. |
| Authorised official | An onboarding reviewer (L2) or above who has been trained and authorised in writing to take rejection decisions. |
| Application of mind | A recorded reading of the facts, the documents and the alternatives, so that the decision is not a mechanical output of a rule or a score. |
| Reason code | A code from section 6.2 stored with the decision. |
| Neutral message | A message that gives no risk category, no screening result and no suspicion. |
| Working day | Every day except Sundays, the second and fourth Saturdays, and public holidays on the Partner Bank's list (working day as defined in CORP-GDL-006). |

## 4 Roles and responsibilities

| Role | Responsibility |
|---|---|
| Authorised official | Takes the decision, selects the reason code and records the reasons. |
| Second reviewer | Checks any decision coded R3, R6 or suspected forgery before a message goes. |
| Financial Crime Operations | Considers an STR when referred (CMP-SOP-003). |
| Principal Officer | Decides whether to file the STR; receives true sanctions matches. |
| Head of Onboarding Operations | Owns this SOP; reviews rejection statistics monthly. |

## 5 Principles

### 5.1 No automated rejection

A rule, a fraud engine or a vendor tool may route an application to a queue or pause it. It may not reject it. Every rejection is reviewed and decided by an authorised official. The decision on KYC compliance is not outsourced to a vendor.

### 5.2 Application of mind and recorded reasons

Before a rejection the authorised official must:

1. read the evidence in the case, not only the flag that routed it;
2. consider whether another document, another path (ONB-SOP-001 §5.3) or the exception route in section 5.4 would resolve the problem;
3. record the decision, the reason code, a free-text reason in the official's own words, the official's identity and the date and time in IST.

The Customer Acceptance Policy must not exclude persons who are financially or socially disadvantaged, including persons with disabilities.

### 5.3 Neutral communication and confidentiality

The applicant is never told the risk category or its reasons, a screening result, the existence of an STR or a suspicion. The standard message is: "We could not complete your application with the information provided. You may apply again." Where documents were unclear, the message may say which document to resend. The fact that an STR has been or may be filed is confidential (Prevention of Money-laundering Act, 2002, s.12(2); Rules, r.8(6)). Where continuing customer due diligence would alert the applicant to a suspicion, the official stops due diligence and refers the case for an STR instead.

### 5.4 People who must not be rejected for the wrong reason

- An applicant who cannot complete biometric authentication because of injury, illness or old age, and who receives a benefit under section 7 of the Aadhaar Act, is not rejected: the exception route is used, with an official identifying the applicant by offline verification or a certified OVD, and the case entered in the central exception database.
- An applicant with a disability whose liveness check fails is not rejected for that reason alone: the liveness check shall not exclude persons with special needs, and another verification mode is offered.
- An applicant who has no Aadhaar is not rejected for that reason (ONB-SOP-001 §5.5).

## 6 Rejection procedure

### 6.1 Steps

1. The system routes the application with a suggested reason. The case is assigned to an authorised official the same working day.
2. The official applies mind (section 5.2) and either approves, asks for more information, or rejects.
3. For R3, R6 or suspected forgery, the second reviewer confirms before any message is sent.
4. A neutral message goes to the applicant within one working day of the decision.
5. If the case meets section 7.3, it is referred to Financial Crime Operations on the same day.
6. The decision, evidence and message are filed (section 9).

### 6.2 Reason codes

| Code | Reason | Applicant told |
|---|---|---|
| R1 | Customer due diligence incomplete: applicant did not provide required information | "Information incomplete" |
| R2 | Documents unreliable or could not be verified | Which document to resend, if safe |
| R3 | Screening result `true_match` | Neutral message only |
| R4 | V-CIP session: prompting observed at the applicant's end | Neutral message only |
| R5 | PAN verification failed after three attempts and Form 60 not applicable | "PAN could not be verified" |
| R6 | Suspicion, with a risk that further questions would tip the applicant off | Neutral message only |

### 6.3 Re-application

| Code | When the applicant may apply again |
|---|---|
| R1, R2, R5 | At any time, with corrected information |
| R4 | Seven days or more after the rejection; the V-CIP workflow flags the earlier rejection to the next Official (ONB-SOP-002 §6.1) |
| R3, R6 | An application is accepted for processing, but is handled by a Financial Crime Operations reviewer and not by the standard queue |

A previous rejection is not a bar. Each application is decided on its own facts with application of mind.

## 7 Special cases

### 7.1 True sanctions match

If screening returns `true_match` against `un_sc`, `ofac_sdn` or `mha_uapa` (CMP-SOP-005), the official does not open the Account and codes R3. The second reviewer confirms. The case goes to the Principal Officer the same day. The applicant receives only the neutral message. The official does not explain, answer questions about the match, or tell the applicant to apply through another channel.

### 7.2 Documents that look forged

The official preserves the images and the audit trail, codes R2 with the note "suspected forgery", and does not return or comment on the documents. A second reviewer confirms. If the forgery was found during a V-CIP session, it is also reported as a cyber event under RSK-SOP-007 (ONB-SOP-002 §5.4). The case goes to Financial Crime Operations under section 7.3.

### 7.3 When a rejection leads to an STR consideration

An STR is considered whenever the applicant would not or could not provide CDD material and suspicion exists, a sanctions match is confirmed, documents look forged, or the applicant has disclosed an intention to defraud. Opening an Account is a transaction, and a suspicious transaction includes an attempted one, so a rejected application can be reported (Prevention of Money-laundering Act, 2002, s.12(1)(b); Rules, r.2(1)(g) and r.2(1)(h)). The Principal Officer files within seven working days of being satisfied that the transaction is suspicious (CMP-SOP-003).

## 8 Exceptions and edge cases

### 8.1 Worked example: the fraud engine scores an application high

At 10:14 IST on Monday 6 October 2025 the fraud engine scores an application 91 out of 100 and routes it. An authorised official opens it at 11:30, reads the documents, finds a blurred driving licence and a valid second OVD in the applicant's DigiLocker, and asks the applicant to share the DigiLocker record. The application is not rejected. Had the engine been allowed to reject at 10:14, Kosha would have breached the rule against rejection without application of mind.

### 8.2 Worked example: a true sanctions match

An applicant's name, date of birth and nationality match an entry on `un_sc`. The official codes R3. The second reviewer confirms on Monday 6 October 2025. The Principal Officer is satisfied the same day that the attempted account opening is suspicious. The day of satisfaction is day 0. Seven working days run to Wednesday 15 October 2025 (7, 8, 9, 10, 13, 14 and 15 October; Saturday 11 October is a second Saturday and Sunday 12 October a Sunday, so neither counts), the last day for the STR, which the Principal Officer files (CMP-SOP-003 §4.2). The applicant sees only: "We could not complete your application with the information provided."

### 8.3 Worked example: forged passport

An applicant's passport image shows a mismatched font in the date of issue. The official codes R2 with "suspected forgery", preserves the image, and a second reviewer agrees. The applicant is told "We could not verify the document you sent; you may apply again with a clear copy", nothing about forgery. The case goes to Financial Crime Operations, which considers an STR the same day.

### 8.4 Other cases

- An applicant refuses PAN and Form 60: CDD cannot be completed; code R1; consider an STR (section 7.3).
- An elderly applicant fails biometric authentication three times: the exception route of section 5.4, not R1.
- An applicant with a disability fails liveness: another mode is offered (section 5.4).
- An applicant previously rejected for R4 applies again through V-CIP on day 6 after the rejection: because R4 allows re-application only seven days or more after the rejection, the application is accepted on day 7, and the V-CIP workflow flags the earlier rejection to the Official.
- An applicant discloses fraud intent when asked for source of funds: R6; no questions about it; STR consideration; neutral message.
- An applicant's rejection reason is requested by a Customer Service agent: the agent gives the neutral message only.

## 9 Records

Kosha keeps, for five years from the date of rejection, the decision, reason code, the official's reasons, the second reviewer's confirmation, the evidence and the message sent. The Master Direction gives no period for applications that never become relationships; five years is a Kosha policy choice, in line with CMP-POL-006. Records of an STR consideration are kept with the Principal Officer's files.

## 10 Related documents

- ONB-SOP-001 Digital Onboarding SOP
- ONB-SOP-002 Video-KYC (V-CIP) Procedure
- ONB-SOP-009 Minor Accounts SOP
- CMP-SOP-003 STR and CTR Filing to FIU-IND SOP
- CMP-SOP-005 Sanctions and PEP Screening SOP
- RSK-SOP-007 CERT-In and RBI Cyber Incident Reporting SOP

## 11 Regulatory references

| Topic | Reference |
|---|---|
| Customer Acceptance Policy; no rejection without application of mind | Master Direction – KYC Direction, 2016, para 11; KYC (2nd Amendment) Directions, 2025, 14 August 2025 |
| Rejection reviewed by an authorised official | RBI FAQs on the Master Direction on KYC, 9 June 2025, Q34 |
| V-CIP rejections | para 18 |
| Attempted transactions; confidentiality | Prevention of Money-laundering Act, 2002, s.12(1)(b), s.12(2); Rules, r.2(1)(g), r.2(1)(h), r.8(6) |
