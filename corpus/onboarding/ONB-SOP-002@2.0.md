# Video-KYC (V-CIP) Procedure

| Document control | |
|---|---|
| Document code | ONB-SOP-002 |
| Version | 2.0 |
| Status | Effective |
| Effective date | 2025-12-20 |
| Review due | 2026-12-20 |
| Department | Onboarding |
| Document type | SOP |
| Owner | Head of Onboarding Operations |
| Approver | Chief Compliance Officer |
| Classification | Internal |
| Regulatory references | Reserve Bank of India (Commercial Banks – Know Your Customer) Directions, 2025 (RBI/DOR/2025-26/169, 28 November 2025), para 26 (uses of V-CIP); Reserve Bank of India (Commercial Banks – Know Your Customer) Directions, 2025, para 27(1) (infrastructure), para 27(2) (procedure), para 27(3) (records); Reserve Bank of India (Commercial Banks – Know Your Customer) Directions, 2025, para 17(9) (screening); Reserve Bank of India, KYC (2nd Amendment) Directions, 2025 (RBI/2025-26/75, 14 August 2025), liveness check not to exclude persons with special needs |
| Tags | v-cip, video-kyc, liveness, aadhaar-xml, e-pan, concurrent-audit, assisted-v-cip |

## Revision history

| Version | Date | Summary |
|---|---|---|
| 2.0 | 2025-12-20 | Re-cited to the Commercial Banks KYC Directions, 2025 (paras 26-27); Aadhaar XML or Secure QR age changed from 3 days to the three-working-day rule of the 2023 amendments; added the special-needs liveness rule. |
| 1.2 | 2023-03-01 | Added assisted V-CIP through Business Correspondents and the concurrent-audit gate. |
| 1.1 | 2022-11-14 | Added India-only IP address control and geo-tagging. |
| 1.0 | 2022-06-01 | First issue. |

> Kosha Financial and Nilgiri Bank are fictional. The regulations cited are real; nothing here is legal or compliance advice.

## 1 Purpose

This SOP governs the Video-based Customer Identification Process (V-CIP) at Kosha Financial Services Private Limited ("Kosha"): a live, recorded video session in which a trained official verifies a Customer's identity. The official is a Kosha officer authorised by Nilgiri Bank Limited ("the Partner Bank") to act as its official for this purpose, so the decision stays with an official of the bank. A Customer verified this way is recorded as `v_cip` and is treated as verified face to face. The rules reflect paras 26 and 27 of the Reserve Bank of India (Commercial Banks – Know Your Customer) Directions, 2025, which bind the Partner Bank and apply to Kosha under the outsourcing agreement.

## 2 Scope

V-CIP is used for four purposes (Directions, para 26):

1. identifying a new individual Customer, including a sole proprietor (who also supplies e-documents of business-activity proof);
2. converting a `min_kyc` Account to full KYC (ONB-SOP-003);
3. periodic KYC refresh where the Customer chooses video (ONB-SOP-004);
4. the full-KYC path that is offered first in non-face-to-face onboarding (ONB-SOP-001 §5.3).

It is not used for applicants who are physically outside India (section 8.2), or for minors (ONB-SOP-009).

## 3 Definitions

| Term | Meaning |
|---|---|
| V-CIP Official | A Kosha KYC Operations officer, authorised by the Partner Bank to act as its official for V-CIP, who has completed V-CIP training and holds the authority to accept or reject. |
| Concurrent Auditor | A KYC Operations reviewer who did not conduct the session and who audits it before the Account becomes operational. |
| Offline Aadhaar XML / Secure QR | The Aadhaar record the Customer generates from UIDAI and shares with Kosha, with a digital signature. |
| e-PAN | PAN issued in electronic form by the issuing authority, digitally signed. |
| Working day | Every day except Sundays, the second and fourth Saturdays, and public holidays on the Partner Bank's list (working day as defined in CORP-GDL-006). A first, third or fifth Saturday counts. |
| Age of an XML or QR record | The number of working days from the day after it was generated or retrieved up to and including the day of the V-CIP session. |

## 4 Roles and responsibilities

| Role | Responsibility |
|---|---|
| V-CIP Official | Runs the session, rejects it if any prompting is seen, records the decision and reasons. |
| Concurrent Auditor | Audits each session and approves or returns it before activation. |
| Head of Onboarding Operations | Owns this SOP and the written session workflow. |
| Chief Information Security Officer | Owns the platform controls in section 5 and the security audit. |
| Head of KYC Compliance | Confirms the question bank and the screening step. |

## 5 Platform controls

### 5.1 Hosting, encryption and data ownership

- The V-CIP application and its servers sit on infrastructure that the outsourcing agreement treats as the Partner Bank's own secured network domain, and every session originates from that domain. If a vendor's cloud is used, ownership of the data rests with the Partner Bank, and all data including the video is moved to servers exclusively owned or leased by the Partner Bank, operated by Kosha under the outsourcing agreement, immediately after the session. The vendor keeps no copy.
- The session is end-to-end encrypted.
- Consent is recorded in an auditable manner that cannot be altered afterwards.
- The platform meets the baseline cyber-security framework that applies to Kosha through the Partner Bank (CORP-POL-003).

### 5.2 Location and network controls

- Connections from IP addresses outside India are blocked, and spoofed or masked addresses are detected and blocked.
- Live GPS geo-tagging and a date and time stamp are written on every recording.
- A session whose geo-tag falls outside India is ended and logged as rejected.

### 5.3 Liveness and face matching

The platform runs liveness and spoof detection and matches the live face with the photograph in the identity record. Artificial intelligence may assist, but the V-CIP Official makes the decision. The liveness check must not exclude persons with special needs: no blinking, smiling or other gesture may be made a condition of passing (Directions, para 27(1) Explanation, as inserted on 14 August 2025).

### 5.4 Security testing

- The platform is subject to vulnerability assessment and penetration testing and a security audit by an auditor empanelled by CERT-In, with critical gaps closed before go-live and the tests repeated periodically.
- Functional and performance tests of the application and its APIs are run before each release.
- Detected, attempted and near-miss cases of forged identity feed the platform's workflow rules. A forged identity case is reported as a cyber event under RSK-SOP-007.

## 6 Session procedure

### 6.1 Before the session

1. The Customer is told in the app that the session is recorded and agrees. The agreement is stored.
2. The system checks whether the Customer is new or existing, was previously rejected, or appears on a negative list, and shows the V-CIP Official the result. A negative-list name goes to screening under CMP-SOP-005.
3. The V-CIP Official works from the written session workflow and follows it in order.

### 6.2 Identity information sources

The V-CIP Official obtains the Customer's identity information from one of:

- Aadhaar OTP-based e-KYC;
- offline Aadhaar verification (XML or Secure QR);
- a CKYCR record retrieved with the KYC Identifier (ONB-SOP-005);
- an equivalent e-document of an officially valid document (OVD), including one issued through DigiLocker.

The Aadhaar number is redacted wherever UIDAI authentication is not being carried out. If the current address differs from the one in the OVD, the Official captures a record of the current address (ONB-GDL-006 §4).

### 6.3 Age of Aadhaar XML or Secure QR

The Aadhaar XML or Secure QR code must be no older than three working days from the date of the V-CIP session. If the information was obtained but the process could not be completed in one go, the V-CIP session must take place within three working days of obtaining it, with no incremental risk. An older record is refused and the Customer generates a fresh one (Directions, para 27(2)).

| Record generated | V-CIP on | Age in working days | Result |
|---|---|---|---|
| Fri 2 Jan 2026 | Tue 6 Jan 2026 | 3 (Sat 3, Mon 5, Tue 6) | Accepted |
| Fri 2 Jan 2026 | Wed 7 Jan 2026 | 4 | Fresh record needed |
| Mon 5 Jan 2026 | Thu 8 Jan 2026 | 3 | Accepted |
| Mon 5 Jan 2026 | Fri 9 Jan 2026 | 4 | Fresh record needed |

### 6.4 During the session

1. The Official varies the sequence and type of questions from a question bank so that the interaction is shown to be real time. Questions are drawn at random.
2. The Official confirms the Customer's economic and financial profile.
3. If any prompting or coaching is observed at the Customer's end, the Official rejects the session (reason code R4 in ONB-SOP-008 §6.2).
4. The Customer's face is matched to the photograph in the Aadhaar or OVD record.
5. If the video call drops or disconnects, the session ends. A fresh session starts from step 1. Pausing and reconnecting must not create more than one video file for the same session.
6. The Official checks for a previously rejected application or a negative-list name that the workflow flagged.

### 6.5 PAN

The Official captures a clear image of the PAN unless the Customer supplies an e-PAN, and verifies the PAN with the issuing authority, including through DigiLocker. A printed copy of an e-document, including a printed e-PAN, is not valid: the Customer must show the PAN card itself or provide the e-PAN in electronic form (Directions, para 27(2)). The Official matches the photograph and details in the Aadhaar or OVD record and the PAN with the person on camera.

### 6.6 Closing the session and concurrent audit

1. The Official records audio, video and a photograph, and sets the decision: accept, reject or refer.
2. The Concurrent Auditor reviews every accepted session on the same working day, within four working hours of the session's end. The auditor approves or returns it.
3. The Account is not operational until the auditor approves. The Customer remains `prospect` in that interval (Directions, para 27(2)).
4. On approval the KYC type is set to `v_cip`, the Customer status moves to `active`, and the CKYC upload clock of ONB-SOP-005 §5.1 starts.

### 6.7 Assisted V-CIP

A Business Correspondent may help at the Customer's end, for example with a device or connectivity. The session itself is still conducted by a Kosha V-CIP Official, and the Business Correspondent's details are recorded with the session.

## 7 Recording and records

All data and recordings are stored in systems located in India, time-stamped and searchable. The Official's credentials and activity log are preserved. Retention follows CMP-POL-006: identity records are kept for five years after the Account is closed or the relationship ends, whichever is later (Directions, para 27(3)).

## 8 Exceptions and edge cases

### 8.1 Worked example: Aadhaar XML across a weekend

A Customer generates an Aadhaar XML on Friday 2 January 2026 and joins the session on Tuesday 6 January. Saturday 3 January 2026 is a first Saturday, so it is a working day; Sunday 4 January is not. Counted in working days the record is three days old (Saturday 3, Monday 5 and Tuesday 6 January), so it is accepted, even though four calendar days have passed. If she had joined on Wednesday 7 January, the record would be four working days old and a fresh one would be needed.

### 8.2 Worked example: NRI dialling in from abroad

A Customer who is an NRI opens the V-CIP link while in Dubai. The platform sees an IP address outside India and refuses the connection; if a VPN masks the address and the geo-tag is outside India, the session is ended and logged as rejected. V-CIP is not available to a Customer who is outside India. The Customer is directed to the certified-copy route in ONB-SOP-007 §6, or may use V-CIP after returning to India.

### 8.3 Worked example: dropped call

A session has run for 11 minutes when the Customer's connection fails. The 11 minutes are not continued: the Customer rejoins, a new session starts, and the Official begins at step 1 with fresh questions. The first recording is kept as an incomplete session. The three-working-day limit on the information obtained in section 6.3 continues to run from its original date.

### 8.4 Worked example: printed e-PAN

A Customer holds an e-PAN as a PDF but offers a colour printout to the camera. The printout is not valid. She is asked to open the PDF on screen in the Official's view, or to show the PAN card; the Official then verifies the PAN with the issuing authority.

### 8.5 Other cases

- Prompting heard at the Customer's end: reject (section 6.4).
- Account approved by the Official but the audit is pending: no operation until approved (section 6.6).
- A vendor asks to keep a copy of recordings for model training: refused; the vendor keeps no data (section 5.1).
- Customer with a facial difference who cannot blink: the Official proceeds on other liveness cues; no gesture is required (section 5.3).

## 9 Related documents

- ONB-SOP-001 Digital Onboarding SOP
- ONB-SOP-003 Min-KYC to Full-KYC Upgrade SOP
- ONB-SOP-005 CKYC Upload and Download SOP
- ONB-SOP-007 NRI Onboarding SOP
- ONB-SOP-008 Onboarding Rejection Handling
- ONB-GDL-006 OVD Verification Checklist
- CMP-SOP-005 Sanctions and PEP Screening SOP
- RSK-SOP-007 CERT-In and RBI Cyber Incident Reporting SOP

## 10 Regulatory references

| Topic | Reference |
|---|---|
| Uses of V-CIP | Commercial Banks – KYC Directions, 2025, para 26 |
| Infrastructure | para 27(1) |
| Procedure, three-working-day rule, printed e-documents, concurrent audit | para 27(2) |
| Records in India | para 27(3) |
| Name on a negative list | para 17(9) |
| Liveness and persons with special needs | KYC (2nd Amendment) Directions, 2025, 14 August 2025 |
