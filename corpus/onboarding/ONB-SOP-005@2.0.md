# CKYC Upload and Download SOP

| Document control | |
|---|---|
| Document code | ONB-SOP-005 |
| Version | 2.0 |
| Status | Effective |
| Effective date | 2026-01-05 |
| Review due | 2027-01-05 |
| Department | Onboarding |
| Document type | SOP |
| Owner | Head of KYC Operations |
| Approver | Chief Compliance Officer |
| Classification | Internal |
| Regulatory references | Reserve Bank of India (Commercial Banks – Know Your Customer) Directions, 2025 (RBI/DOR/2025-26/169, 28 November 2025), para 65 (Central KYC Records Registry); Reserve Bank of India, Commercial Banks – KYC Amendment Directions, 2025 (RBI/2025-26/166, 29 December 2025), Explanation to para 65(10) (responsibility for a downloaded record); Reserve Bank of India (Commercial Banks – Know Your Customer) Directions, 2025, para 25 (records of Aadhaar OTP-based e-KYC accounts); Prevention of Money-laundering (Maintenance of Records) Rules, 2005, r.9(1A) to r.9(1H) and r.10(1) |
| Tags | ckyc, ckycr, cersai, upload, download, kyc-identifier, otp-flag, reliance |

## Revision history

| Version | Date | Summary |
|---|---|---|
| 2.0 | 2026-01-05 | Reflects the 29 December 2025 amendment: a bank relying on a current, compliant downloaded record need not re-verify identity or address; the last uploader or updater is responsible. Re-cited to para 65 of the 2025 Directions. |
| 1.1 | 2024-06-03 | Added the 7-day update rule and the OTP-based flag. |
| 1.0 | 2022-09-12 | First issue. |

> Kosha Financial and Nilgiri Bank are fictional. The regulations cited are real; nothing here is legal or compliance advice.

## 1 Purpose

This SOP sets out how Kosha Financial Services Private Limited ("Kosha") uploads Customer KYC records to the Central KYC Records Registry (CKYCR), retrieves records from it, and keeps them up to date. The CKYCR is operated by the Central Registry of Securitisation Asset Reconstruction and Security Interest of India (CERSAI), authorised by Gazette notification S.O. 3183(E) of 26 November 2015.

## 2 Scope

It applies to every individual Customer onboarded or refreshed by Kosha for Nilgiri Bank Limited ("the Partner Bank"), on every KYC type. It covers uploads at account opening, updates on change, downloads at onboarding or refresh, and the handling of records flagged as OTP-based.

## 3 Definitions

| Term | Meaning |
|---|---|
| CKYC number (KYC Identifier) | The 14-digit identifier the CKYCR issues to a Customer after de-duplication. |
| Upload | Sending a new KYC record to the CKYCR. |
| Download | Retrieving an existing KYC record from the CKYCR. |
| Last uploader or updater | The regulated entity that most recently uploaded or updated the record. |
| Current record | A record in which no document's validity has lapsed and no later change is known. |
| Compliant record | A record that meets the customer due diligence standard of the Commercial Banks – KYC Directions, 2025. |
| Prefix | The letter that marks the account type in the CKYC record: S for small, L for simplified, O for Aadhaar OTP-based; none for a normal account. |

## 4 Roles and responsibilities

| Role | Responsibility |
|---|---|
| CKYC Operations (KYC Operations) | Prepares, uploads and reconciles records; handles rejections from the CKYCR. |
| Head of KYC Operations | Owns this SOP; reports any missed deadline to the Head of KYC Compliance. |
| Onboarding reviewer | Decides whether a downloaded record is acceptable (section 6). |
| Customer | Gives consent for download and tells Kosha of changes. |

## 5 Upload

### 5.1 Timing

A Customer's KYC record is uploaded within 10 days of the commencement of the account-based relationship (Prevention of Money-laundering (Maintenance of Records) Rules, 2005, r.9(1A); Directions, para 65(2)). The 10 days start on the date the Account is opened or, for `v_cip`, the date the concurrent audit approves. Day 1 is the day after. Records for individual accounts opened on or after 1 January 2017 are in scope. For earlier accounts, the record is uploaded when KYC is next refreshed (ONB-SOP-004) or updated information is obtained.

### 5.2 What is uploaded

The KYC record in the CKYCR template: personal details, photograph, identity and address documents, PAN, and the Customer's consent. The Aadhaar number is never uploaded in full: it is masked, or the Aadhaar record is uploaded as the offline verification or e-KYC response allows (ONB-SOP-001 §5.10). Kosha keeps a copy of what it uploaded.

### 5.3 Account types and prefixes

| Account type | Prefix | Used by Kosha for |
|---|---|---|
| Normal | none | `full_kyc`, `v_cip`, `ckyc_download` |
| Small | S | Small accounts (ONB-SOP-003 §9) |
| Aadhaar OTP-based | O | `min_kyc` |
| Simplified | L | Not used by Kosha |

When the account type changes (for example from OTP-based to normal after an upgrade, or from minor to normal at 18), Kosha sends an update request.

### 5.4 Technical specification

| Item | Requirement |
|---|---|
| Documents | Scanned in grey-scale, 150 to 200 dpi |
| Photograph | Passport-style, 200 x 230 pixels, under 50 kb |
| Size | At most 350 kb per individual KYC record |
| Formats | tif, tiff, pdf, jpeg, jpg |
| Bulk upload | By SFTP, with a digitally signed master zip |
| Access | Each Kosha user holds a digital signature certificate |

### 5.5 Records flagged as OTP-based

The upload of a `min_kyc` Customer carries the "OTP-based" flag. Another bank must not rely on such a record to open an account (Directions, para 25). Kosha applies the same rule in reverse: a downloaded record flagged O is never accepted as the basis of an account opening (section 8.3).

## 6 Download

### 6.1 Consent and retrieval

1. The Customer gives the CKYC number or Kosha retrieves it using the Customer's identity details.
2. The Customer gives explicit consent in the app. A refusal is respected: Kosha then collects documents afresh (ONB-SOP-001 §5.5).
3. Kosha retrieves the record online. The retrieval is logged with the consent record. A record retrieved is used only for the purpose consented to and is not passed to any third party (Rules, r.9(1F)).

### 6.2 When fresh documents are still needed

Kosha does not ask for fresh documents on a downloaded record unless one of these applies:

1. the record shows a change from information Kosha holds;
2. the record is incomplete;
3. the validity of a document in the record has lapsed;
4. the record is not compliant with the Directions;
5. Kosha needs more for identity, address, enhanced due diligence or the Customer's risk profile (para 65(10)).

### 6.3 Verification responsibility

The entity that last uploaded or updated the record is responsible for verifying the identity and address in it. A bank that downloads and relies on a current, compliant record does not have to re-verify the identity or address; it stays responsible for every other aspect of customer due diligence (Directions, para 65(10) Explanation, inserted on 29 December 2025). At Kosha this means:

| Step | Kosha does it? |
|---|---|
| Re-check the downloaded identity and address documents against the OVD checklist | No, for a current, compliant record |
| Re-authenticate the Aadhaar or re-capture the address proof | No |
| Verify the PAN with the issuing authority | Yes (ONB-SOP-001 §5.2) |
| Confirm the applicant is the person in the record (photograph and details match) | Yes |
| Screen against `un_sc`, `ofac_sdn`, `mha_uapa` and `internal_pep` | Yes (CMP-SOP-005) |
| Assign the risk category and apply enhanced due diligence for non-face-to-face onboarding | Yes (ONB-SOP-001 §5.8 and §5.9) |

Where Kosha is itself the last uploader or updater, it is responsible for the identity and address in its upload and verifies them to ONB-GDL-006 before upload.

## 7 Updates

1. Within 7 days of obtaining updated or additional information from the Customer or from a refresh, Kosha uploads an update (Rules, r.9(1D); Directions, para 65(8)). Day 1 is the day after Kosha obtains the information.
2. When another regulated entity updates a record Kosha has relied on, the CKYCR informs Kosha. CKYC Operations retrieves the update and applies it to the KYC profile. Under section 6.3, no re-verification is needed if the record is current and compliant.
3. A change of account type (section 5.3) is an update.

## 8 Exceptions and edge cases

### 8.1 Worked example: upload on day 11

An Account is opened on Tuesday 3 March 2026. The 10 days are calendar days and run to Friday 13 March 2026; Saturday 14 March is a second Saturday, but that does not extend them. If the upload is made on Saturday 14 March it is day 11 and late. It is logged as a control failure and reported to the Head of KYC Compliance with the cause. The upload is still made at once; the delay is not a reason to skip it.

### 8.2 Worked example: expired document in a downloaded record

A Customer gives a CKYC number. The record holds a driving licence whose validity ended on 30 November 2025. Kosha retrieves it on 5 February 2026. The validity has lapsed (section 6.2, item 3), so Kosha asks for a fresh document under ONB-GDL-006. The other documents in the record are not re-verified.

### 8.3 Worked example: record flagged OTP-based

A Customer offers a CKYC number whose record carries prefix O, created at another bank. Kosha does not accept it as the basis of an account opening and offers the `min_kyc` journey or a video session instead (ONB-SOP-001 §5.3).

### 8.4 Worked example: address changed after the upload

A Customer tells Kosha on Friday 20 March 2026 that she has moved. Kosha takes her declaration and updates her profile and the CKYC record within 7 days: by Friday 27 March 2026. On 10 April 2026 another bank updates the same record with an address that differs again. The CKYCR informs Kosha; CKYC Operations retrieves the update, applies it, and, because the other bank is now the last updater, does not re-verify that address if the record is current and compliant. Before 29 December 2025 Kosha's earlier procedure required re-verification.

### 8.5 Other cases

- A Customer refuses consent for download: collect documents afresh.
- A Customer's minor account converts to a normal account at 18: send an update request (ONB-SOP-009 §7).
- A foreign national Customer: the CKYC record uses the residential status "Foreign National" and the address-proof rule for foreign nationals in ONB-GDL-006 §4.
- A downloaded record is complete and current but Kosha wants more for the risk profile: Kosha may ask for more documents under section 6.2, item 5.

## 9 Records

The upload acknowledgement, consent record, retrieval log and each update are kept under CMP-POL-006: identity records for five years after the Account is closed or the relationship ends, whichever is later.

## 10 Related documents

- ONB-SOP-001 Digital Onboarding SOP
- ONB-SOP-003 Min-KYC to Full-KYC Upgrade SOP
- ONB-SOP-004 Periodic Re-KYC SOP
- ONB-GDL-006 OVD Verification Checklist
- CMP-POL-006 Record Retention Policy (PMLA)
- CMP-SOP-005 Sanctions and PEP Screening SOP

## 11 Regulatory references

| Topic | Reference |
|---|---|
| CKYCR, upload and update timelines, download rules | Commercial Banks – KYC Directions, 2025, para 65; Prevention of Money-laundering (Maintenance of Records) Rules, 2005, r.9(1A) to r.9(1H) |
| Responsibility for a downloaded record | Explanation to para 65(10), Commercial Banks – KYC Amendment Directions, 2025, 29 December 2025 |
| OTP-based records not to be relied on by other banks | para 25 |
| Copy of identity records | Rules, r.10(1) |
