# Digital Onboarding SOP

| Document control | |
|---|---|
| Document code | ONB-SOP-001 |
| Version | 3.0 |
| Status | Effective |
| Effective date | 2025-12-20 |
| Review due | 2026-12-20 |
| Department | Onboarding |
| Document type | SOP |
| Owner | Head of Onboarding Operations |
| Approver | Chief Compliance Officer |
| Classification | Internal |
| Regulatory references | Reserve Bank of India (Commercial Banks – Know Your Customer) Directions, 2025 (RBI/DOR/2025-26/169, 28 November 2025), paras 13, 17, 18, 19, 20, 21, 23, 24, 25, 26-27, 44, 65; Prevention of Money-laundering Act, 2002, s.11A; Prevention of Money-laundering (Maintenance of Records) Rules, 2005, r.9 |
| Tags | onboarding, pan, aadhaar-otp, min-kyc, full-kyc, v-cip, ckyc, risk-categorisation, duplicate-cif |

> Kosha Financial and Nilgiri Bank are fictional. The regulations cited are real; nothing here is legal or compliance advice.

## Revision history

| Version | Date | Summary |
|---|---|---|
| 3.0 | 2025-12-20 | Re-cited to the Commercial Banks KYC Directions, 2025 after the 2016 Master Direction was repealed on 28 November 2025; added the ckyc_download path and duplicate-CIF handling. |
| 2.1 | 2025-02-03 | Added the not_aadhaar_linked PAN status and the 30-day pause. |
| 2.0 | 2024-03-11 | Aligned the video-session steps with the stand-alone V-CIP procedure (ONB-SOP-002). |
| 1.0 | 2022-01-17 | First issue: app and web journeys. |

## 1 Purpose

This SOP sets out how Kosha Financial Services Private Limited ("Kosha") takes a new Customer from first screen to an operational Account on the app, the web, assisted and partner channels. It fixes the order of checks: PAN validation, choice of verification path, screening, risk categorisation and account opening. It also fixes what Kosha stores about Aadhaar. The Accounts are those of Nilgiri Bank Limited ("the Partner Bank"); the Commercial Banks – KYC Directions, 2025 bind the Partner Bank and reach Kosha through the outsourcing agreement.

## 2 Scope

The SOP applies to every individual applicant aged 18 or above who is resident in India and applies for `savings_regular`, `savings_salary` or a Basic Savings Bank Deposit (BSBD) account. It does not apply to:

- applicants under 18 (see ONB-SOP-009);
- non-resident applicants (see ONB-SOP-007);
- sole-proprietor `current` accounts, which add business-activity proofs to the steps below;
- existing Customers who only need a periodic refresh (see ONB-SOP-004).

## 3 Definitions

| Term | Meaning at Kosha |
|---|---|
| CIF number | The permanent 10-digit identifier of a Customer. It also serves as the Unique Customer Identification Code (UCIC): one per Customer across all Accounts. |
| `min_kyc` | KYC type recorded when identity was established by Aadhaar OTP e-KYC in a non-face-to-face journey. The Account carries the limits in ONB-SOP-003. |
| `full_kyc` | KYC type recorded when identity was established by an officially valid document (OVD), Digital KYC or UIDAI authentication, with PAN, with no limits. |
| `v_cip` | KYC type recorded when identity was established in a live video session under ONB-SOP-002. Treated as on par with a face-to-face verification. |
| `ckyc_download` | KYC type recorded when identity was established from a record retrieved from the Central KYC Records Registry (CKYCR) under ONB-SOP-005. |
| PAN status | The result of verifying the PAN with the issuing authority: `valid`, `invalid` or `not_aadhaar_linked`. |
| Customer status `prospect` | An applicant who has no Account yet. The status becomes `active` when the Account is opened and verified. |

## 4 Roles and responsibilities

| Role | Responsibility |
|---|---|
| Customer | Gives consent, answers questions truthfully, supplies documents. |
| Onboarding reviewer (L2) | Reviews every application that the system routes for a decision; records reasons. |
| V-CIP Official | Conducts live video sessions (ONB-SOP-002). |
| Head of Onboarding Operations | Owns this SOP; approves exceptions listed in section 6. |
| Head of KYC Compliance | Owns the screening and risk-categorisation rules this SOP applies. |

Decision-making on KYC compliance is not outsourced. Partner channels (for example an employer's salary tie-up) may collect documents, but only an official decides to accept or reject (Directions, para 13). Kosha onboarding reviewers and V-CIP Officials act as officials authorised by the Partner Bank for this purpose.

## 5 Procedure

### 5.1 Start and consent

1. The applicant enters name, date of birth and mobile number. Kosha sends an OTP to that mobile number to prove possession.
2. The app shows the privacy notice (LGL-POL-002) and records explicit consent for each data use, including consent to fetch Aadhaar or CKYCR data (LGL-POL-006).
3. A date of birth that gives an age under 18 on the day of application stops the journey and offers the guardian-led journey of ONB-SOP-009.
4. Kosha does not ask for an introduction from an existing Customer (Directions, para 21).

### 5.2 PAN validation

Kosha obtains the PAN (or Form 60 if the applicant has none) and verifies it with the issuing authority, whatever the path. The result is stored as the PAN status.

| PAN status | Meaning | Action |
|---|---|---|
| `valid` | Exists, belongs to the name and date of birth given, and is linked to Aadhaar. | Continue. |
| `invalid` | Not found, or name or date of birth does not match. | Allow two further attempts (three in all); then offer Form 60 if the applicant says there is no PAN; otherwise route to a reviewer. |
| `not_aadhaar_linked` | Exists and matches, but the verification service reports it is not linked to Aadhaar. | Pause the application. The Customer is told to link the PAN with Aadhaar on the income-tax e-filing portal and return. The draft is kept for 30 days from the day of the pause. |

A paused application is not a rejection. If the 30 days lapse, the draft closes as "incomplete" and the applicant may start again (ONB-SOP-008 §6 covers re-application). Kosha does not decide whether a PAN is operative; it acts on the status the verification service returns.

### 5.3 Choosing the verification path

| Path | KYC type recorded | Basis | Limits | Next step |
|---|---|---|---|---|
| Aadhaar OTP e-KYC | `min_kyc` | OTP to the Aadhaar-registered mobile, explicit consent | Balance up to ₹1,00,000; credits up to ₹2,00,000 in a financial year; convert within one year | §5.4 |
| Video session | `v_cip` | Live session by a V-CIP Official | None | ONB-SOP-002 |
| CKYCR retrieval | `ckyc_download` | KYC Identifier and explicit consent | None, but see §5.9 | ONB-SOP-005 |
| Assisted or Digital KYC | `full_kyc` | OVD or Digital KYC by an authorised official, with PAN | None | ONB-GDL-006 |

The app offers the video session before any other full-KYC path (Directions, para 44).

### 5.4 Aadhaar OTP e-KYC (`min_kyc`)

1. Explicit consent is recorded. The OTP goes only to the mobile number registered with Aadhaar.
2. The applicant declares that no other Aadhaar OTP-based account exists with any bank. A declaration that proves false is a ground to close the Account (ONB-SOP-003 §7).
3. Alerts and OTPs for the Account go only to that Aadhaar-registered mobile. Changing it follows the Board-approved process described in CMP-POL-001 §3.1.
4. The CKYC upload carries the "OTP-based" flag (ONB-SOP-005 §5.5), so another bank cannot rely on the record to open an account.
5. Kosha starts the conversion reminders of ONB-SOP-003 §6 on day 180.

### 5.5 Full-KYC paths

For `v_cip`, `ckyc_download` and `full_kyc`, the applicant is identified with Aadhaar (authentication or offline verification), an OVD or an e-document, or a KYC Identifier, plus PAN, as listed in ONB-GDL-006. Aadhaar is not mandatory: an applicant who does not give it can use another OVD and is not refused service for that reason (Prevention of Money-laundering Act, 2002, s.11A).

### 5.6 Screening

Before activation the system screens the applicant against `un_sc`, `ofac_sdn`, `mha_uapa` and `internal_pep` under CMP-SOP-005. The decision is `clear`, `potential_match` or `true_match`.

- `clear`: continue.
- `potential_match`: the Account stays unopened until a reviewer clears it or confirms it.
- `true_match`: do not open; follow ONB-SOP-008 §7.1 and CMP-SOP-005. Nothing is said to the applicant about the match.

### 5.7 Duplicate CIF

Customer due diligence is applied at CIF (UCIC) level. Before creating a CIF, the system matches the PAN, the Aadhaar vault token and the date of birth against existing CIFs.

- Match to a CIF that is `active` and KYC-compliant: do not create a second CIF. Open the new Account under the existing CIF number; do not repeat CDD unless the KYC profile is due for refresh (ONB-SOP-004).
- Match to a CIF with status `frozen`, `under_investigation` or `deceased_claim_pending`: stop and route to the Head of KYC Compliance. Give the applicant a neutral message (ONB-SOP-008 §5.3).
- Match to a CIF with status `closed`: reopen under the same CIF number only after fresh CDD.

### 5.8 Risk categorisation

The Customer receives a risk category of `low`, `medium` or `high`. The reasons are never shown to the Customer (Directions, para 20).

| Category | Typical triggers |
|---|---|
| `high` | `ckyc_download` or other non-face-to-face path without video verification (until a video session is done); `internal_pep` hit that a reviewer confirms; nationality or residence in a jurisdiction flagged by the Financial Action Task Force; cash-intensive business. |
| `medium` | Self-employed, `gig_worker` or `sme_owner` with variable income; address in a different state from the OVD with self-declaration only. |
| `low` | Salaried Customers verified by video, OVD or Digital KYC with a verifiable employer. |

The category for each persona, `student` included, follows CMP-SOP-004 §4.1. The risk category is reviewed at least every six months and sets the re-KYC cycle (ONB-SOP-004 §5).

### 5.9 Account opening and activation

1. The Partner Bank opens the Account on Kosha's instruction; the CIF number and Account number are issued.
2. For `v_cip` the Account becomes operational only after the concurrent audit (ONB-SOP-002 §6.6).
3. For `ckyc_download` and any other non-face-to-face path except Aadhaar OTP e-KYC, additional safeguards apply until a video session or face-to-face check is done: no alternate mobile number is linked; the current address is positively confirmed (letter or contact-point verification) before the Account is operated; and the first transaction must be a credit from the Customer's own bank account that is already KYC-compliant (Directions, para 44).
4. The Customer status changes from `prospect` to `active`. The KYC upload to the CKYCR is made within 10 days (ONB-SOP-005 §5.1).

### 5.10 Aadhaar data handling

Kosha stores Aadhaar only as a vault token plus the last four digits. The full number is never written to logs, tickets or screenshots, and is redacted wherever UIDAI authentication is not being carried out (Directions, para 23). Where the applicant gives a current address different from the one in Aadhaar and authentication is used, a self-declaration of the current address is enough.

## 6 Exceptions and edge cases

### 6.1 Worked example: PAN not linked

An applicant submits a PAN on Monday 5 January 2026. The service returns `not_aadhaar_linked`. The application is paused, not rejected, and the draft is kept until 4 February 2026. If she returns on 20 January with the link done, the PAN is re-verified, comes back `valid`, and the journey resumes at the point it stopped. If she returns on 10 February 2026, the draft has closed and she starts again.

### 6.2 Worked example: duplicate CIF

An applicant with salary account CIF 4000012345 (status `active`, `full_kyc`, risk `low`, KYC done 14 months ago) applies for a second savings account. The match is exact on PAN and date of birth. The new Account is opened under CIF 4000012345 with no fresh CDD because the profile is not due for refresh (a `low` customer is refreshed every 10 years). If the same match returned a CIF with status `under_investigation`, the application would go to the Head of KYC Compliance and the applicant would see only "we are unable to complete this application at present".

### 6.3 Worked example: age at the boundary

An applicant born on 5 January 2008 applies on 5 January 2026. She is 18 that day and enters the adult path. An applicant born on 6 January 2008 applying the same day is 17 and is offered the guardian-led journey; he may apply himself from 6 January 2026.

### 6.4 Worked example: non-face-to-face with a downloaded record

A `gig_worker` supplies a KYC Identifier and the CKYCR record is current and compliant. The Account is opened as `ckyc_download` with risk `high`. He transfers ₹500 from his account at another bank as the first transaction; the transfer from a different person's account would be returned. After a video session three weeks later, the risk category is reviewed and may move to `medium`.

### 6.5 Other cases

- Applicant refuses PAN and Form 60: CDD cannot be completed. Do not open; a reviewer considers whether to raise an STR (CMP-SOP-003).
- Applicant has no Aadhaar: use an OVD path. Do not refuse.
- Partner channel sends documents only: the partner may not mark the application accepted (section 4).
- Applicant with a disability who cannot complete biometric or facial steps: use the exception route; do not reject (ONB-SOP-008 §5.4).

## 7 Records

Kosha keeps the application, consent record, PAN status, screening result, path and KYC type, the reviewer's reasons and the risk category for the retention periods in CMP-POL-006: identity records for five years after the Account is closed or the relationship ends, whichever is later. The risk category's reasons are kept but never disclosed.

## 8 Related documents

- ONB-SOP-002 Video-KYC (V-CIP) Procedure
- ONB-SOP-003 Min-KYC to Full-KYC Upgrade SOP
- ONB-SOP-005 CKYC Upload and Download SOP
- ONB-GDL-006 OVD Verification Checklist
- ONB-SOP-008 Onboarding Rejection Handling
- ONB-SOP-009 Minor Accounts SOP
- CMP-SOP-004 Customer Due Diligence and Enhanced Due Diligence SOP
- CMP-SOP-005 Sanctions and PEP Screening SOP

## 9 Regulatory references

| Topic | Reference |
|---|---|
| Customer Acceptance Policy, screening, PAN | Commercial Banks – KYC Directions, 2025, paras 17-19 |
| Risk categorisation and reasons | para 20 |
| No introductions; CIP triggers | para 21 |
| CDD for individuals, Aadhaar handling | para 23 |
| Digital KYC | para 24 |
| Aadhaar OTP e-KYC (non-face-to-face) | para 25 |
| V-CIP | paras 26-27 |
| Non-face-to-face enhanced due diligence | para 44 |
| CKYCR | para 65 |
| Aadhaar not mandatory | Prevention of Money-laundering Act, 2002, s.11A |
