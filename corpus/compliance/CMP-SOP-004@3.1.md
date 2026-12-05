# Customer Due Diligence and Enhanced Due Diligence SOP

| Document control | |
|---|---|
| Document code | CMP-SOP-004 |
| Version | 3.1 |
| Status | Effective |
| Effective date | 2026-01-12 |
| Review due | 2027-01-12 |
| Department | Compliance |
| Document type | SOP |
| Owner | Head of KYC Compliance |
| Approver | Principal Officer |
| Classification | Confidential |
| Regulatory references | Prevention of Money-laundering Act, 2002, ss.11A, 12AA; Prevention of Money-laundering (Maintenance of Records) Rules, 2005, r.9; Reserve Bank of India (Commercial Banks – Know Your Customer) Directions, 2025, paras 5(1)(iv), 5(1)(xiv), 17, 20-23, 30-38, 41, 42, 44, 45, 61, 65; Reserve Bank of India (Commercial Banks – Know Your Customer) Amendment Directions, 2025 (RBI/2025-26/166, 29 December 2025), CKYCR reliance |
| Tags | cdd, edd, beneficial-owner, pep, non-face-to-face, risk-category, ongoing-due-diligence |

> Kosha Financial and Nilgiri Bank are fictional. The regulations cited are real; nothing here is legal or compliance advice.

## Revision history

| Version | Date | Summary |
|---|---|---|
| 3.1 | 2026-01-12 | Re-cited to the 2025 KYC Directions; added the beneficial-owner thresholds table and the 29 December 2025 rule on relying on a downloaded CKYCR record. |
| 3.0 | 2025-04-07 | Added non-face-to-face EDD. |

## 1 Purpose

This SOP sets out the due diligence Kosha applies before and after opening an Account for the Partner Bank: Customer acceptance, customer due diligence ("CDD"), enhanced due diligence ("EDD"), beneficial-ownership checks and ongoing due diligence. It implements the Customer Acceptance Policy and Customer identification procedures in CMP-POL-001 §3.1.

## 2 Scope and roles

It applies to every applicant and Customer. Kosha onboards individuals and sole proprietors. Legal entities reach Kosha only through referrals from the Partner Bank's own corporate channel and corporate tie-ups under SLS-SOP-002; the beneficial-ownership rules in §5 are applied to them. The Head of KYC Compliance owns this SOP, the Head of KYC Operations runs it, and the Principal Officer approves exceptions to it. A bank official, not a vendor tool, makes each accept or reject decision (CMP-POL-001 §3.8).

## 3 Customer acceptance and identification

### 3.1 Customer acceptance

1. No anonymous or fictitious (benami) Account is opened.
2. No Account is opened, and no transaction is carried out, where CDD cannot be completed; consider an STR under CMP-SOP-003 §5 (KYC Directions 2025 para 17(2)).
3. The applicant's name is screened against the sanctions lists before activation (CMP-SOP-005); PAN is verified with the issuing authority, and GST registration where relevant.
4. CDD is applied at the level of the Unique Customer Identification Code: an existing KYC-compliant Customer opening another Account is not put through fresh CDD. Every joint holder goes through CDD.
5. Introductions are never required.

### 3.2 Individuals

CDD for an individual needs one of: the Aadhaar number (only if the applicant seeks a benefit or subsidy under section 7 of the Aadhaar Act, or volunteers it), proof of possession of Aadhaar with offline verification, an OVD or equivalent e-document, or a KYC Identifier retrieved with the applicant's consent; **plus** PAN, e-PAN or Form 60; plus any further business or financial documents the risk profile needs (para 23). Aadhaar is not mandatory for KYC and a service is not denied for lack of it (PMLA s.11A(3)). Where authentication is not needed, the Aadhaar number is redacted on the uploaded document.

### 3.3 Reliance on others and on CKYCR

Kosha relies on a third party only if the records are obtained immediately, the third party is regulated and not in a high-risk jurisdiction, and the Partner Bank keeps ultimate responsibility (para 22). Since 29 December 2025, where Kosha downloads a CKYCR record that is current and compliant, it need not re-verify identity or address; the last uploader or updater is responsible for that verification, and Kosha stays responsible for every other CDD aspect. A record whose document validity has lapsed needs fresh documents (para 65(10)). See ONB-SOP-005.

### 3.4 Occasional transactions

CDD is also required for an occasional transaction of **₹50,000 or more** (single or apparently connected) and for any international money transfer. Deliberate structuring below ₹50,000 is itself a trigger (para 21(6)).

### 3.5 Sole proprietors

For a sole proprietor, CDD of the proprietor under §3.2 is combined with proof of the business activity: any two of the activity documents the Directions list (for example a Udyam registration, a Shops and Establishment certificate, a GST or VAT registration, an Import Export Code or an income-tax return). Where two cannot be obtained, one is enough if the Partner Bank verifies the business through a contact point (KYC Directions 2025 paras 30-32).

## 4 Due diligence by risk category

### 4.1 Standard due diligence and risk categorisation

Each Customer is placed in a `risk_category` of `low`, `medium` or `high` using identity, social and financial status, business, geography, products, delivery channels and expected transaction types (para 20). The reasons are kept confidential. The category is reviewed at least every six months (para 41(1)) and drives Re-KYC: high every 2 years, medium every 8 years, low every 10 years (ONB-SOP-004).

| Category | Typical Customers | Due diligence | Re-KYC | Monitoring |
|---|---|---|---|---|
| `low` | Salaried and `senior_citizen` Customers with full KYC, stable salary credits | CDD under §3 | 10 years | Standard rules |
| `medium` | `gig_worker`, `sme_owner`, `student` with irregular inflows; `min_kyc` Accounts | CDD plus documents for source of funds where transactions exceed the profile | 8 years | Standard rules, tighter thresholds |
| `high` | PEPs, non-face-to-face Customers other than OTP e-KYC, FATF-flagged geography, `nri` with high-risk remittance corridors | EDD under §4.2 | 2 years | Intensive; CMP-SOP-002 |

### 4.2 Enhanced Due Diligence

EDD is applied to every `high` Customer and to the cases below. It is more documents, more approval and more watching, never less.

#### 4.2.1 Non-face-to-face onboarding (other than OTP e-KYC)

For an applicant onboarded without a face-to-face step, and not through Aadhaar OTP e-KYC, all of the following apply (para 44):

1. V-CIP is offered first (ONB-SOP-002).
2. No alternate mobile number is linked after CDD; transactions are allowed only from the mobile number used at opening.
3. The current address is positively confirmed before operations begin, by letter, contact-point verification or delivery of a deliverable.
4. PAN is obtained and verified.
5. The first transaction must be a credit from the applicant's own existing KYC-complied bank account.
6. The Customer is categorised `high` and monitored with enhanced intensity until verified face to face or by V-CIP.

The OTP e-KYC `min_kyc` Account has its own limits, set out in ONB-SOP-003: aggregate deposit balance not above ₹1,00,000, credits not above ₹2,00,000 in a financial year, term loans up to ₹60,000 a year, and conversion within one year.

#### 4.2.2 Politically exposed persons

For a foreign PEP, whether as Customer or beneficial owner: senior-management approval to open; reasonable measures to establish source of funds and source of wealth; enhanced ongoing monitoring; and senior-management approval to continue if an existing Customer or beneficial owner later becomes a PEP. The same applies to family members and close associates (para 45). RBI's definition covers prominent public functions held in a foreign country. Kosha also treats Indian PEPs on the `internal_pep` list as `high`, which is Kosha's policy choice and not an RBI requirement. Screening decisions are in CMP-SOP-005.

#### 4.2.3 Jurisdictions flagged by FATF

Where RBI circulates a FATF statement, Kosha applies EDD proportionate to the risk, examines the background and purpose of the transactions, and keeps written findings available to RBI (para 61). The `high_risk_geo` typology in CMP-SOP-002 detects the transactions.

#### 4.2.4 Address that differs from the document

| Situation | Rule | Source |
|---|---|---|
| Aadhaar authentication route; current address differs from the Aadhaar address | Self-declaration of the current address is accepted | para 23 |
| Deemed OVD used for address (utility bill not older than 2 months, property tax receipt, pension order, employer allotment letter) | The Customer supplies an OVD with the current address within 3 months | para 5(1)(xiv) |
| Periodic updation; only the address changed | Self-declaration, then positive confirmation within 2 months | para 42(3) |
| Non-face-to-face onboarding under §4.2.1 | Positive confirmation before operations | para 44 |

## 5 Beneficial ownership

Beneficial-ownership checks use the thresholds below (para 5(1)(iv); PML Rules r.9(3)). If no individual meets a threshold, the senior managing official is treated as the beneficial owner. Entities listed on an Indian exchange, entities in notified jurisdictions and their subsidiaries are exempt.

| Entity | An individual is a beneficial owner if |
|---|---|
| Company | holds **more than 10%** of shares, capital or profits, or controls it (right to appoint a majority of directors or to control management or policy) |
| Partnership firm | holds **more than 10%** of capital or profits |
| Unincorporated association or body of individuals (including societies) | holds **more than 15%** of property, capital or profits |
| Trust | is the author, a trustee, or a beneficiary with **10% or more**, or exercises ultimate effective control |

The operators differ: "more than" for companies, partnerships and associations, "10% or more" for trusts.

## 6 Ongoing due diligence

Transactions are monitored against the Customer's profile and risk (para 39; CMP-SOP-002). The risk category is reviewed at least every six months. KYC is updated every 2, 8 or 10 years by risk, with three advance intimations and three reminders (ONB-SOP-004). The Customer must submit updated documents within 30 days of any change. A CKYCR update from another entity is retrieved and applied. Accounts of multi-level marketing companies are closely monitored (para 41(2)).

## 7 Edge cases and worked examples

1. **A shareholder holding exactly 10%.** A company's shareholder holds exactly 10%. The company test is "more than 10%", so the shareholder is not a beneficial owner by ownership alone; another holder at 10.01% is. The same 10% holding in a **trust** as a beneficiary does make the person a beneficial owner ("10% or more"). An association member at exactly 15% is not one ("more than 15%").
2. **Address differs from Aadhaar.** An applicant's Aadhaar shows New Delhi but she lives in Chennai. In the Aadhaar route she self-declares the Chennai address and onboarding proceeds. If she was onboarded non-face-to-face outside OTP e-KYC, Kosha must also confirm the Chennai address before operations. If a deemed OVD such as a utility bill dated within the last 2 months is used, an OVD showing the Chennai address is due within 3 months. At a later periodic updation where only the address has changed, self-declaration is followed by positive confirmation within 2 months.
3. **Structuring below ₹50,000.** A walk-in sends three transfers of ₹49,000 on one day. Each is below ₹50,000 but the transfers are apparently connected and deliberately split: CDD is required and an STR assessment follows.
4. **Existing Customer becomes a PEP.** A `low` Customer is elected to a foreign legislature. Senior-management approval is needed to continue the relationship, source-of-wealth is established, and the Customer is moved to `high`.
5. **Customer refuses documents.** The Account is not opened; consider an STR. If asking would tip off a suspect, stop and file the STR instead.
6. **Downloaded record with a lapsed document.** A KYC Identifier is retrieved on 14 January 2026 for a record uploaded in 2024, but the passport shown has expired. The record is not current and compliant, so the 29 December 2025 reliance does not apply; Kosha collects a fresh OVD.

## 8 Records

CDD and EDD files, the reasoning for acceptance or refusal and PEP approvals are identification records, kept at least five years after the relationship ends (CMP-POL-006). EDD information under PMLA s.12AA is kept five years from the transaction date.

## 9 Related documents

CMP-POL-001, CMP-SOP-002, CMP-SOP-003, CMP-SOP-005, CMP-POL-006, ONB-SOP-001, ONB-SOP-002, ONB-SOP-003, ONB-SOP-004, ONB-SOP-005, ONB-SOP-008.
