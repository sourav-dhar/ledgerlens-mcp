# Sanctions and PEP Screening SOP

| Document control | |
|---|---|
| Document code | CMP-SOP-005 |
| Version | 2.0 |
| Status | Effective |
| Effective date | 2025-10-06 |
| Review due | 2027-04-06 |
| Department | Compliance |
| Document type | SOP |
| Owner | Head of Financial Crime Operations |
| Approver | Principal Officer |
| Classification | Confidential |
| Regulatory references | Unlawful Activities (Prevention) Act, 1967, s.51A; Ministry of Home Affairs order on the procedure for implementation of s.51A, 2 February 2021 (corrigenda 15 March 2023, 29 August 2023, 22 April 2024); Weapons of Mass Destruction and their Delivery Systems (Prohibition of Unlawful Activities) Act, 2005, s.12A; Ministry of Finance order, 1 September 2023; Master Direction – Know Your Customer (KYC) Direction, 2016, para 41 (politically exposed persons), Annex II (UAPA order) and Annex III (WMD order); Prevention of Money-laundering (Maintenance of Records) Rules, 2005, r.8(6) |
| Tags | sanctions, pep, screening, uapa, wmd, un-sc, ofac, internal-pep, potential-match |

> Kosha Financial and Nilgiri Bank are fictional. The regulations cited are real; nothing here is legal or compliance advice.

## Revision history

| Version | Date | Summary |
|---|---|---|
| 2.0 | 2025-10-06 | Re-based on the screening vendor's v5 service; added deferred-screening rules and the daily full re-screen after the vendor's overnight list build. |
| 1.3 | 2024-05-20 | Added the WMD Act s.12A order of 1 September 2023. |

## 1 Purpose

This SOP tells Financial Crime Operations how Kosha screens applicants, Customers and payment counterparties against sanctions and politically-exposed-person lists for the Partner Bank, how each hit is decided, and what Kosha does when a hit is a listed person. The lists are supplied through a screening vendor (CMP-GDL-011).

## 2 Scope and roles

| Role | Duty |
|---|---|
| L1 analyst, Financial Crime Operations | Reviews every `potential_match` and records the reasoning |
| L2 investigator | Confirms or rejects a hit; prepares UAPA and WMD reports |
| Head of Financial Crime Operations | Countersigns every `clear` decision on a name hit against `un_sc` or `mha_uapa` and every `true_match` |
| Principal Officer (the Partner Bank's officer on record with FIU-IND) | Informs the nodal officers and files the STR; Kosha's Financial Crime Operations prepares the communications |
| Head of KYC Operations | Holds applications pending a screening decision |

## 3 Lists, decisions and cadence

### 3.1 Screening lists

| List code | Contents | Basis |
|---|---|---|
| `un_sc` | UN Security Council ISIL (Da'esh) and Al-Qaida Sanctions List (resolutions 1267, 1989, 2253), Taliban Sanctions List (1988), the DPRK list (1718) and the Schedules to the Prevention and Suppression of Terrorism (Implementation of Security Council Resolutions) Order, 2007 | Verified every day under the Master Direction |
| `mha_uapa` | Persons and entities under UAPA s.51A and the First and Fourth Schedules to UAPA; the designated list under WMD Act s.12A published on the FIU-IND portal | UAPA and WMD orders; checked on establishing a relationship and daily |
| `ofac_sdn` | US Treasury Specially Designated Nationals | Partner Bank's correspondent-banking policy; **not an Indian legal requirement** |
| `internal_pep` | Politically exposed persons, their family members and close associates, foreign and Indian | Master Direction para 41 for foreign PEPs; Indian PEPs by Kosha policy |

### 3.2 Decisions

| Decision | Meaning | Next step |
|---|---|---|
| `clear` | The name does not refer to the listed person; reasoning recorded | Proceed |
| `potential_match` | Name resemblance with enough shared data that it cannot be dismissed | L1 review (§5.1) |
| `true_match` | The Customer or counterparty is the listed person, confirmed by L2 and the Head of Financial Crime Operations | §5.2 to §5.4 |

A screening request in transit has a status (`deferred`, §6), but `deferred` is not a decision.

### 3.3 When screening happens

| Trigger | What is screened | Time limit for L1 |
|---|---|---|
| Onboarding | Applicant, every joint holder, proprietor, nominee where given, beneficial owner | 4 hours; the Account is not activated before a decision |
| List update | Every active Customer against the changed entries (delta), within 4 hours of the vendor's update | 4 hours |
| Daily | Full book re-screen from 02:00 IST, after the vendor's 01:00 IST overnight build (CMP-GDL-011 §6.1), because additions, deletions and changes must all be taken into account | next working day, 12:00 IST (working day as defined in CORP-GDL-006) |
| Payment | Counterparty names on cross-border wires and inward remittances before release; designated persons are never processed | 1 hour; payment stays held |

## 4 Scoring bands

The vendor returns a score from 0 to 100 and a band (CMP-GDL-011 §5). Kosha's handling:

| Vendor band | Score | Kosha action |
|---|---|---|
| `EXACT` | 95-100 | `potential_match`; L1 review; likely L2 |
| `STRONG` | 85-94 | `potential_match`; L1 review |
| `POSSIBLE` | 70-84 | `potential_match`; L1 review |
| `WEAK` | 50-69 | `clear` unless another identifier agrees (year of birth, nationality, identity number); then `potential_match` |
| none returned | below 50 | `clear` |

## 5 Handling hits

### 5.1 `potential_match`

L1 compares name variants, date of birth, nationality, identity number, address country and role against the list entry, records the comparison, and either recommends `clear` or escalates to L2. A name resemblance with a different date of birth and a different nationality, and no other agreeing identifier, is recorded as `clear` with the reasoning, countersigned by the Head of Financial Crime Operations for `un_sc` and `mha_uapa`; it is never dismissed silently. If any other identifier agrees, the hit stays a `potential_match` and goes to L2 and the Principal Officer for a reasoned decision.

### 5.2 `true_match` against a UAPA listing (s.51A)

1. Do not alert the Customer (tipping-off; PML Rules r.8(6)).
2. The Principal Officer informs the Central Nodal Officer in the Ministry of Home Affairs (Counter Terrorism and Counter Radicalisation Division) immediately, by fax, post and email, with copies to the State Nodal Officer and to RBI and FIU-IND. Accounts that only resemble a listed person are reported to FIU-IND as well as to the Ministry. Kosha's internal target is within 2 hours of the confirmation.
3. Where the match is **beyond doubt**, prevent the person from transacting. The freezing order is issued by the Central Nodal Officer without prior notice.
4. File an STR covering all transactions carried out or attempted (CMP-SOP-003 §5).
5. A Customer who disputes a freeze applies in writing; Kosha forwards the application to the nodal officer within **two working days** (working day as defined in CORP-GDL-006). Kosha does not decide. Access for basic expenses is allowed only after the Ministry of External Affairs has notified the UN Security Council and no negative decision has come within **48 hours**; Kosha only forwards the request.

### 5.3 `true_match` against the WMD Act s.12A list

Do not carry out the transaction. The Principal Officer immediately informs the Central Nodal Officer (the Director, FIU-IND) with full particulars, copies to the State Nodal Officer and to RBI. If funds are beyond doubt covered, prevent transactions and inform the Central Nodal Officer by email, fax and post without delay. An application to unfreeze is forwarded within two working days.

### 5.4 `internal_pep`

A PEP hit is not a block. A `true_match` on `internal_pep` triggers enhanced due diligence under CMP-SOP-004 §4.2.2: senior-management approval, source-of-wealth enquiry and the `high` risk category. A family member or close associate of a PEP is treated as a PEP. A beneficial owner who is a PEP counts, whether or not the Customer is.

## 6 When the screening vendor is unavailable

If the vendor returns a server error, a time-out or `429` (CMP-GDL-011 §6.3), the request is marked `deferred` and queued.

1. Onboarding: the Account is not activated; the application waits.
2. Payments: the cross-border wire stays held.
3. Retries run every 5 minutes with back-off for up to 4 hours.
4. After 4 hours the Head of Financial Crime Operations decides whether to continue the hold, switch to the secondary manual list check, or return the application, and records why.
5. No deferred item is treated as `clear`.
6. When the vendor recovers, deferred items are screened in order of age before new requests.

## 7 Edge cases and worked examples

1. **Same name, different date of birth.** An applicant named like a `un_sc` entry scores 88 (`STRONG`). The entry's date of birth is 1961 and its nationality is not Indian; the applicant was born in 1994, is Indian, and no other identifier matches. L1 records `clear` with the comparison; the Head of Financial Crime Operations countersigns on the same day. If the applicant's passport number had matched the entry, the hit would stay `potential_match` and go to the Principal Officer.
2. **A list update at 14:10 IST.** The vendor reports a new `mha_uapa` entry at 14:10 IST on a working day. The delta screen runs by 18:10 IST at the latest. A Customer who matches is held and L1 reviews within 4 hours. The nightly full re-screen from 02:00 IST also covers it.
3. **A PEP's relative.** The spouse of a foreign Minister applies for a `savings_regular` Account and the name scores 92 against `internal_pep`. L1 escalates, L2 confirms the relationship, the decision is `true_match`, the Account is opened only after senior-management approval, and the Customer is `high`.
4. **A WEAK score with an agreeing identifier.** A score of 62 would normally be `clear`, but the hit's year of birth matches. It becomes a `potential_match`.
5. **Vendor down at onboarding.** At 11:00 IST a `student` applicant is `deferred`; at 15:00 IST retries are still failing. At 15:00 IST is the 4-hour mark, so the Head of Financial Crime Operations decides; the application is not activated until a decision exists.
6. **Designated person attempts an inward remittance.** The transaction is not carried out, the payment is held, and an STR covers the attempt.

## 8 Records

Each screening, each decision, the L1 comparison, the countersignature and every nodal-officer communication are kept as identification records for at least five years (CMP-POL-006).

## 9 Related documents

CMP-POL-001, CMP-SOP-003, CMP-SOP-004, CMP-POL-006, CMP-GDL-007, CMP-GDL-011, ONB-SOP-008, LGL-SOP-005.
