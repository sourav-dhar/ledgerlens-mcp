# CKYC Upload and Download SOP

| Document control | |
|---|---|
| Document code | ONB-SOP-005 |
| Version | 1.1 |
| Status | Superseded |
| Effective date | 2024-06-03 |
| Review due | 2025-06-03 |
| Department | Onboarding |
| Document type | SOP |
| Owner | Head of KYC Operations |
| Approver | Chief Compliance Officer |
| Classification | Internal |
| Regulatory references | Master Direction – Know Your Customer (KYC) Direction, 2016 (DBR.AML.BC.No.81/14.01.001/2015-16, 25 February 2016), para 56 (Central KYC Records Registry); Master Direction – Know Your Customer (KYC) Direction, 2016, para 17 (records of Aadhaar OTP-based e-KYC accounts); Prevention of Money-laundering (Maintenance of Records) Rules, 2005, r.9(1A) to r.9(1H) and r.10(1) |
| Tags | ckyc, ckycr, cersai, upload, download, kyc-identifier, otp-flag, re-verification |

## Revision history

| Version | Date | Summary |
|---|---|---|
| 1.1 | 2024-06-03 | Added the 7-day update rule and the OTP-based flag. |
| 1.0 | 2022-09-12 | First issue. |

> Kosha Financial and Nilgiri Bank are fictional. The regulations cited are real; nothing here is legal or compliance advice.

## 1 Purpose

This SOP sets out how Kosha Financial Services Private Limited ("Kosha") uploads Customer KYC records to the Central KYC Records Registry (CKYCR), retrieves records from it, and keeps them up to date. The CKYCR is operated by the Central Registry of Securitisation Asset Reconstruction and Security Interest of India (CERSAI), authorised by Gazette notification S.O. 3183(E) of 26 November 2015. The rules applied are those of the Reserve Bank of India Master Direction – Know Your Customer (KYC) Direction, 2016 ("the Master Direction") and the Prevention of Money-laundering (Maintenance of Records) Rules, 2005 ("the Rules").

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
| Compliant record | A record that meets the customer due diligence standard of the Master Direction. |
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

A Customer's KYC record is uploaded within 10 days of the commencement of the account-based relationship (Prevention of Money-laundering (Maintenance of Records) Rules, 2005, r.9(1A); Master Direction, para 56). The 10 days start on the date the Account is opened or, for `v_cip`, the date the concurrent audit approves. Day 1 is the day after. Records for individual accounts opened on or after 1 January 2017 are in scope. For earlier accounts, the record is uploaded when KYC is next refreshed (ONB-SOP-004) or updated information is obtained.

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

The upload of a `min_kyc` Customer carries the "OTP-based" flag. Another bank must not rely on such a record to open an account (Master Direction, para 17). Kosha applies the same rule in reverse: a downloaded record flagged O is never accepted as the basis of an account opening (section 8.3).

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
4. the record is not compliant with the Master Direction;
5. Kosha needs more for identity, address, enhanced due diligence or the Customer's risk profile (Rules, r.9(1C); Master Direction, para 56).

### 6.3 Verification on download

When Kosha downloads a record it re-verifies the identity and address in it as it would for a Customer who had just handed over those documents. A downloaded record is a convenience for collecting the documents, not a substitute for Kosha's own check. At Kosha this means:

| Step | Kosha does it? |
|---|---|
| Re-check the downloaded identity and address documents against the OVD checklist | Yes (ONB-GDL-006) |
| Re-authenticate the Aadhaar by UIDAI or offline verification where it is the document | Yes |
| Verify the PAN with the issuing authority | Yes (ONB-SOP-001 §5.2) |
| Confirm the applicant is the person in the record (photograph and details match) | Yes |
| Screen against `un_sc`, `ofac_sdn`, `mha_uapa` and `internal_pep` | Yes (CMP-SOP-005) |
| Assign the risk category and apply enhanced due diligence for non-face-to-face onboarding | Yes (ONB-SOP-001 §5.8 and §5.9) |

If Kosha cannot complete the re-verification from the downloaded images, it asks the Customer for fresh documents. The result of the re-verification is recorded on the Customer's KYC profile. Where Kosha is itself the last uploader or updater, it verifies identity and address to ONB-GDL-006 before upload, so that other banks do not have to rely on an unchecked record.

## 7 Updates

1. Within 7 days of obtaining updated or additional information from the Customer or from a refresh, Kosha uploads an update (Rules, r.9(1D); Master Direction, para 56). Day 1 is the day after Kosha obtains the information.
2. When another regulated entity updates a record Kosha has relied on, the CKYCR informs Kosha. CKYC Operations retrieves the update and applies it to the KYC profile. Kosha re-verifies the changed identity or address under section 6.3 before it applies the update.
3. A change of account type (section 5.3) is an update.

## 8 Exceptions and edge cases

### 8.1 Worked example: upload on day 11

An Account is opened on Tuesday 4 June 2024. The 10 days run to Friday 14 June 2024. If the upload is made on Saturday 15 June it is day 11 and late. It is logged as a control failure and reported to the Head of KYC Compliance with the cause. The upload is still made at once; the delay is not a reason to skip it.

### 8.2 Worked example: expired document in a downloaded record

A Customer gives a CKYC number. The record holds a driving licence whose validity ended on 30 April 2024. Kosha retrieves it on 5 June 2024. The validity has lapsed (section 6.2, item 3), so Kosha asks for a fresh document under ONB-GDL-006. The other documents in the record are re-verified as in section 6.3.

### 8.3 Worked example: record flagged OTP-based

A Customer offers a CKYC number whose record carries prefix O, created at another bank. Kosha does not accept it as the basis of an account opening and offers the `min_kyc` journey or a video session instead (ONB-SOP-001 §5.3).

### 8.4 Worked example: address changed after the upload

A Customer tells Kosha on Friday 21 June 2024 that she has moved. Kosha takes her declaration, verifies the new address to ONB-GDL-006 and updates the CKYC record within 7 days: by Friday 28 June 2024. On 10 July 2024 another bank updates the same record with a different address. The CKYCR informs Kosha; CKYC Operations retrieves the update, re-verifies the address under section 6.3 and then applies it to the KYC profile. Kosha does not rely on the other bank's verification.

### 8.5 Other cases

- A Customer refuses consent for download: collect documents afresh.
- A Customer's minor account converts to a normal account at 18: send an update request (ONB-SOP-009 §7).
- A foreign national Customer: the CKYC record uses the residential status "Foreign National" and the address proof rules for foreign nationals in ONB-SOP-007.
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
| CKYCR, upload and update timelines, download rules | Master Direction – KYC Direction, 2016, para 56; Prevention of Money-laundering (Maintenance of Records) Rules, 2005, r.9(1A) to r.9(1H) |
| OTP-based records not to be relied on by other banks | para 17 |
| Copy of identity records | Rules, r.10(1) |
