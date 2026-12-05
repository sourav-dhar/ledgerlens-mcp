# OVD Verification Checklist

| Document control | |
|---|---|
| Document code | ONB-GDL-006 |
| Version | 4.0 |
| Status | Effective |
| Effective date | 2025-12-20 |
| Review due | 2027-12-20 |
| Department | Onboarding |
| Document type | Guideline |
| Owner | Head of KYC Operations |
| Approver | Head of Onboarding Operations |
| Classification | Internal |
| Regulatory references | Reserve Bank of India (Commercial Banks – Know Your Customer) Directions, 2025 (RBI/DOR/2025-26/169, 28 November 2025), para 5(1)(xiv) (officially valid document, deemed OVD); Reserve Bank of India (Commercial Banks – Know Your Customer) Directions, 2025, para 5(1)(v) (certified copy) and para 5(1)(x) (equivalent e-document); Reserve Bank of India (Commercial Banks – Know Your Customer) Directions, 2025, para 23 (customer due diligence for individuals), para 24 (Digital KYC) and para 27(2) (printed e-documents in V-CIP); Prevention of Money-laundering (Maintenance of Records) Rules, 2005, r.2 and r.9(18) |
| Tags | ovd, deemed-ovd, proof-of-address, certified-copy, aadhaar-masking, pan, name-change, nri |

## Revision history

| Version | Date | Summary |
|---|---|---|
| 4.0 | 2025-12-20 | Re-cited to the Commercial Banks KYC Directions, 2025; added the date-arithmetic rules for utility bills and the three-month current-address window. |
| 3.1 | 2024-10-14 | Added the name-change rule for marriage. |
| 3.0 | 2023-08-21 | Added equivalent e-documents. |
| 1.0 | 2021-11-08 | First issue. |

> Kosha Financial and Nilgiri Bank are fictional. The regulations cited are real; nothing here is legal or compliance advice.

## 1 Purpose

This checklist tells a Kosha onboarding reviewer, V-CIP Official or authorised official which documents prove identity and address, what to check on each, and what to do when a document does not fit. It applies the Commercial Banks – KYC Directions, 2025 to the documents Kosha Customers actually present.

## 2 Scope

It covers individuals and sole proprietors on every path in ONB-SOP-001 §5.3 and refreshes under ONB-SOP-004. It does not cover documents for the business-activity proofs of a sole proprietor, which are listed in CMP-SOP-004.

## 3 Officially valid documents

### 3.1 The list

An officially valid document (OVD) is one of:

1. a passport;
2. a driving licence;
3. proof of possession of an Aadhaar number, in a form that the Unique Identification Authority of India (UIDAI) issues;
4. a Voter's Identity Card issued by the Election Commission of India;
5. a job card issued under the Mahatma Gandhi National Rural Employment Guarantee Act (NREGA), duly signed by an officer of the State Government;
6. a letter issued by the National Population Register containing the name and address.

### 3.2 Checks on each document

| Document | Check before accepting | Reject or refer if |
|---|---|---|
| Passport | Unexpired on the day of verification; photograph matches; data page and machine-readable zone agree; address from the last page if current | Expired; photograph does not match; pages altered |
| Driving licence | Unexpired on the day of verification; photograph matches; issuing authority and number legible | Expired; no photograph; number illegible |
| Aadhaar (proof of possession) | A form UIDAI issues (for example the e-Aadhaar PDF or the Aadhaar PVC card); QR code reads; number masked to the last four digits in the copy Kosha keeps | Number shown in full in a stored copy; QR does not read |
| Voter's Identity Card | Issued by the Election Commission of India; photograph matches; address present | Photograph missing; address missing |
| NREGA job card | Signed by an officer of the State Government; name, address and photograph present | Signature absent or not by a State Government officer |
| NPR letter | Issued by the National Population Register; name and address match the application | Issuer not the National Population Register |

### 3.3 PAN is not an OVD

The Permanent Account Number is not an OVD. A Customer may not use a PAN card to prove identity or address. The PAN, e-PAN or Form 60 is a separate requirement for every Customer and is verified with the issuing authority (ONB-SOP-001 §5.2). A reviewer who sees "PAN card" ticked as an identity document returns the application for another document.

### 3.4 Aadhaar handling

Aadhaar is not mandatory for KYC. Where UIDAI authentication is not being carried out, the Aadhaar number is redacted. Kosha stores only a vault token and the last four digits (ONB-SOP-001 §5.10). A reviewer never copies an Aadhaar number into a ticket, a chat or a note.

### 3.5 Validity

Kosha accepts an OVD only if its validity has not lapsed on the day of verification. This is a Kosha control. For a record retrieved from the Central KYC Records Registry, a lapsed validity means fresh documents are needed (ONB-SOP-005 §6.2).

## 4 Proof of current address

If the OVD does not show the current address, the Customer gives one of the following "deemed OVD" documents for address only:

| Deemed OVD | Condition |
|---|---|
| Utility bill: electricity, telephone, post-paid mobile, piped gas, water | Not more than two months old |
| Property or municipal tax receipt | Carries the address |
| Pension or family pension payment orders issued to retired employees by government departments or public sector undertakings | Carries the address |
| Letter of allotment of accommodation from an employer (State or Central Government, statutory or regulatory body, public sector undertaking, scheduled commercial bank, financial institution, listed company), or a leave-and-licence agreement with such an employer | Official accommodation |

The Customer must submit an OVD with the current address within three months of opening. Kosha counts the three months from the date the Account is opened. Where Aadhaar authentication is used, a self-declaration of the current address is enough in place of a deemed OVD. For a foreign national whose OVD has no address, Kosha accepts a document issued by a foreign government department or a letter from the foreign Embassy or Mission in India.

A bill's age is measured from the bill date. A bill is accepted if its date is on or after the same calendar date two months before the day of verification.

## 5 Equivalent e-documents and Digital KYC

An equivalent e-document is an electronic OVD carrying the issuing authority's valid digital signature, including one issued through DigiLocker. The reviewer verifies the digital signature under the Information Technology Act, 2000 and takes a live photograph of the Customer. A printed copy of an e-document, including a printed e-PAN, is not valid in a V-CIP session (ONB-SOP-002 §6.5). Digital KYC follows para 24 of the Directions: a live photograph of the Customer and of the original OVD, captured through Kosha's own authenticated application with the application form number, GPS co-ordinates and the official's details watermarked, and an OTP to the Customer's own mobile number as the signature. The OTP must never be sent to the authorised official's mobile number.

## 6 Certified copies

A certified copy is a copy compared with the original by an authorised official, who records the comparison on the copy. Self-attestation by the Customer is not certification.

For a Customer who is a non-resident Indian (NRI) or person of Indian origin (PIO), a copy certified by any of the following is accepted:

- authorised officials of overseas branches of Indian scheduled commercial banks;
- branches of overseas banks with which Indian banks have relationships;
- a Notary Public abroad;
- a Court Magistrate;
- a Judge;
- the Indian Embassy or Consulate General in the country where the Customer resides.

A certified-copy onboarding is non-face-to-face, so the additional safeguards of ONB-SOP-001 §5.9 apply (see also ONB-SOP-007 §6).

## 7 Name differences

An OVD stays valid when the Customer's name has changed, if the change is supported by a marriage certificate issued by the State Government or a Gazette notification. The reviewer records both names and the supporting document on the KYC profile. A name that differs only in the order of its parts, or in initials written in full on one document, is referred to a reviewer, who may accept it with a note.

## 8 Worked examples and edge cases

### 8.1 Worked example: utility bill dates

A Customer is verified on Monday 5 January 2026. An electricity bill dated 5 November 2025 is accepted: it is on the same calendar date two months back. A bill dated 4 November 2025 is not accepted. A mobile bill dated 20 December 2025 from a prepaid connection is not accepted at all: only post-paid mobile bills are listed.

### 8.2 Worked example: the three-month window

A Customer opens an Account on 5 January 2026 with an Aadhaar showing a Delhi address and a post-paid mobile bill dated 18 December 2025 showing his Chennai address. The bill is accepted as a deemed OVD. He must submit an OVD with the Chennai address by 5 April 2026, or use the Aadhaar self-declaration route earlier. Kosha sends a reminder at 60 days, on 6 March 2026.

### 8.3 Worked example: expired driving licence

A Customer presents a driving licence whose validity ended on 14 July 2025, on 5 January 2026. Kosha does not accept it as an OVD. The reviewer offers another OVD, the e-Aadhaar or a renewed licence from DigiLocker. The Customer is not rejected for lack of that one document.

### 8.4 Worked example: name changed on marriage

A Customer's passport shows her maiden name and her Voter's Identity Card shows her married name. She supplies a marriage certificate issued by the State Government. Both OVDs are valid and the reviewer records both names. Without the certificate or a Gazette notification, the application is returned.

### 8.5 Other cases

- A Customer offers a PAN card as proof of identity: not an OVD (section 3.3).
- An NREGA job card with no signature of a State Government officer: not an OVD.
- A landline telephone bill dated 3 September 2025, presented on 5 January 2026: more than two months old, not accepted.
- A Customer who is illiterate gives a thumb impression in a face-to-face journey: accepted, recorded by the official.
- Joint accounts: every holder submits documents.

## 9 Related documents

- ONB-SOP-001 Digital Onboarding SOP
- ONB-SOP-002 Video-KYC (V-CIP) Procedure
- ONB-SOP-005 CKYC Upload and Download SOP
- ONB-SOP-007 NRI Onboarding SOP
- CMP-SOP-004 Customer Due Diligence and Enhanced Due Diligence SOP

## 10 Regulatory references

| Topic | Reference |
|---|---|
| OVD, deemed OVD, current address | Commercial Banks – KYC Directions, 2025, para 5(1)(xiv); Prevention of Money-laundering (Maintenance of Records) Rules, 2005, r.9(18) |
| Certified copy | para 5(1)(v) |
| Equivalent e-document | para 5(1)(x) |
| CDD for individuals; Aadhaar not mandatory | para 23 |
| Digital KYC | para 24 |
| Printed e-documents in V-CIP | para 27(2) |
