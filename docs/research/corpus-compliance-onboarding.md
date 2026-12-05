# Research: real Indian regulation behind the Compliance (CMP) and Onboarding/KYC (ONB) corpus

Date: 2026-12-05. Facts are as of the latest amendment I could confirm from a primary source on that date (each source below states its own "updated as on" date). Company, customers and procedures in the corpus are fictional; every regulation cited here is real.

## How to read this

- One section per document to be written (19 in total: 10 CMP, 9 ONB). Each has: **Rules** (what an SOP would encode), **Citations**, **Changed over time** (version traps for a superseded v1 and an effective v2), **Edge cases** (at least five, each tied to a cited rule) and **Tables**.
- Citations use short codes defined in the source list. Paragraph numbers for the KYC Directions refer to the **2025 Commercial Banks text ([KYC-25])**, not to the repealed 2016 Master Direction ([KYC-16]); the two are numbered differently (see the renumbering table in section 0).
- **UNVERIFIED** marks anything I could not confirm from the primary owner (blocked page, search-snippet-only, or memory). The full list is in section 21. Do not put an UNVERIFIED item into the corpus as fact without a second look.
- "Reg. entity" below means a commercial bank. Kosha Financial's licence class is not given in the brief. If Kosha is a **small finance bank or payments bank**, the KYC text is a sibling instrument with the same substance but different paragraph numbers (RBI issued separate KYC Directions for each class on 28 Nov 2025). I assumed a **commercial bank**.
- Items marked "design note" are my suggestions for making the SOP internally consistent; they are not regulatory text.

## Source list (all primary; fetched 2026-12-05 unless noted)

| Code | Issuer and instrument | Reference and date | URL |
|---|---|---|---|
| KYC-25 | RBI, Reserve Bank of India (Commercial Banks – Know Your Customer) Directions, 2025 (updated as on 27 Nov 2026) | RBI/DOR/2025-26/169, DOR.AML.REC.No.88/14.01.002/2025-26, 28 Nov 2025 | https://www.rbi.org.in/Scripts/BS_ViewMasDirections.aspx?id=13141 |
| KYC-16 | RBI, Master Direction – Know Your Customer (KYC) Direction, 2016 (last updated 14 Aug 2025). **Repealed 28 Nov 2025** | DBR.AML.BC.No.81/14.01.001/2015-16, 25 Feb 2016 | https://www.rbi.org.in/Scripts/BS_ViewMasDirections.aspx?id=11566 |
| AMD-0625 | RBI, KYC (Amendment) Directions, 2025 | RBI/2025-26/51, DOR.AML.REC.30/14.01.001/2025-26, 12 Jun 2025 | https://www.rbi.org.in/Scripts/BS_ViewMasDirections.aspx?id=12866 |
| AMD-0825 | RBI, KYC (2nd Amendment) Directions, 2025 | RBI/2025-26/75, DOR.AML.REC.46/14.01.001/2025-26, 14 Aug 2025 | https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=12893 |
| AMD-1225 | RBI, Commercial Banks – KYC Amendment Directions, 2025 (CKYCR responsibility) | RBI/2025-26/166, DOR.AML.REC.370/14.01.002/2025-26, 29 Dec 2025 | https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=13242 |
| AMD-0926 | RBI, Commercial Banks – KYC Amendment Directions, 2026 (certified copy for NRI/PIO/FPI) | RBI/2026-27/257, DOR.AML.REC.226/14.01.002/2026-27, 18 Sep 2026 | https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=13699 |
| AMD-1126 | RBI, Commercial Banks – KYC Second Amendment Directions, 2026 (debit-hold SOP) | RBI/2026-27/311, DoR.AML.REC.No.263/14-01-001/2026-27, 27 Nov 2026 | https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=13763 |
| REPEAL-PPI | RBI, Compliance with KYC norms (PSP/PSO cross-reference circular; states the 2016 MD was repealed 28 Nov 2025) | RBI/2025-26/101, CO.DPSS.POLC.No.S-955/02-30-010/2025-26, 28 Nov 2025 | https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=13171 |
| AMD-JAN20 | RBI, Amendment to MD on KYC (introduced V-CIP, digital KYC) | RBI/2019-20/138, DOR.AML.BC.No.27/14.01.001/2019-20, 9 Jan 2020 | https://www.rbi.org.in/scripts/NotificationUser.aspx?Mode=0&Id=11783 |
| KYC-FAQ | RBI, FAQs on Master Direction on KYC | 9 Jun 2025 (written against the 2016 numbering) | https://www.rbi.org.in/commonman/Upload/English/FAQs/PDFs/KYC09062025.pdf |
| PMLA | Prevention of Money-laundering Act, 2002 (15 of 2003), ss. 11A, 12, 12AA, 13, 14 (FIU-IND copy) | consolidated text; s.12 substituted by Act 2 of 2013 w.e.f. 15-02-2013 | https://fiuindia.gov.in/pdfs/AML_legislation/PMLA_Act_2002.pdf |
| RULES | Prevention of Money-laundering (Maintenance of Records) Rules, 2005, G.S.R. 444(E), 1 Jul 2005, as amended (FIU-IND consolidated copy; amendment date of the copy not stated, see section 20) | Rules 2, 3, 3A, 4, 5, 7, 8, 9, 9A, 10 | https://fiuindia.gov.in/pdfs/AML_legislation/PMLA_2005.pdf |
| FIU-FAQ | FIU-IND, FAQs (obligations, thresholds, time limits) | undated page | https://fiuindia.gov.in/files/FAQs/faqs.html |
| FIU-FMT | FIU-IND, Reporting Format – Introduction (FINnet 2.0 / FINGate 2.0), v1.14, effective 18 Jun 2024 | supersedes v1.13 | https://fiuindia.gov.in/pdfs/quicklinks/Reporting_Format.pdf |
| FIU-UM | FIU-IND, User Manual FINGate 2.0 – Reports, v1.6, 12 Jun 2023 | | https://fiuindia.gov.in/pdfs/quicklinks/User_Manual_FINGate_Reports.pdf |
| UAPA-ORD | MHA (CTCR Division), Order on procedure for implementation of s.51A UAPA, 2 Feb 2021, F.No.14014/01/2019/CFT (corrigenda 15 Mar 2023, 29 Aug 2023, 22 Apr 2024); reproduced as Annex I of [KYC-25] | | via [KYC-16] Annex II text and [KYC-25] ¶56 |
| WMD-ORD | MoF, Procedure for implementation of s.12A WMD Act, 2005, Order dated 1 Sep 2023 (Director FIU-IND is Central Nodal Officer); Annex II of [KYC-25] | | via [KYC-25] ¶57 |
| MINORS | RBI, Opening of and operation in deposit accounts of minors | RBI/2025-26/26, DOR.MCS.REC.17/01.01.003/2025-26, 21 Apr 2025 (embeds DBOD.Leg.BC.158/C.90(H)-76, 29 Dec 1976) | https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=12835 |
| PPI-MD | RBI, Master Directions on Prepaid Payment Instruments (updated as on 30 Sep 2026) | RBI/DPSS/2021-22/82, CO.DPSS.POLC.No.S-479/02.14.006/2021-22, 27 Aug 2021 | https://www.rbi.org.in/Scripts/BS_ViewMasDirections.aspx?id=12156 |
| FEMA-5R | RBI, Foreign Exchange Management (Deposit) Regulations, 2016 (amended up to 29 Jun 2026) | Notification FEMA 5(R)/2016-RB, 1 Apr 2016 | https://www.rbi.org.in/Scripts/BS_ViewMasDirections.aspx?id=10325 |
| NRI-FAQ | RBI, FAQ "Accounts in India by non-residents" (NRE / FCNR(B) / NRO comparison table) | undated page | https://www.rbi.org.in/Scripts/FAQDisplay.aspx?Id=52 |
| REMIT | RBI, Master Direction – Remittance of Assets (updated 29 Jun 2026) | RBI/FED/2015-16/8, FED MD 13/2015-16 | https://www.rbi.org.in/Scripts/BS_ViewMasDirections.aspx?id=10197 |
| MISC-FED | RBI, Master Direction – Miscellaneous (updated 13 May 2026) | RBI/FED/2017-18/14, FED MD 19/2015-16 | https://www.rbi.org.in/Scripts/BS_ViewMasDirections.aspx?id=10203 |
| PD-2018 | RBI, Storage of Payment System Data | RBI/2017-18/153, DPSS.CO.OD No.2785/06.08.005/2017-2018, 6 Apr 2018 | https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=11244&Mode=0 |
| PD-FAQ | RBI, FAQs on Storage of Payment System Data | page undated (see section 20) | https://www.rbi.org.in/Scripts/FAQView.aspx?Id=130 |
| COMP-20 | RBI, Compliance functions in banks and Role of CCO (**superseded 31 Jul 2026**) | RBI/2020-21/35, DoS.CO.PPG./SEC.02/11.01.005/2020-21, 11 Sep 2020 | https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=11962&Mode=0 |
| COMP-26 | RBI, Commercial Banks – Compliance Function Directions, 2026 | RBI/DoS/2026-27/408, DoS.CO.PPG.2/11.01.005/2026-27, 31 Jul 2026 | https://www.rbi.org.in/Scripts/BS_ViewMasDirections.aspx?id=13645 |
| MISC-25 | RBI, Commercial Banks – Miscellaneous Directions, 2025 (updated 19 Oct 2026), Part I "Preservation of Records" | RBI/DOR/2025-26/174, DOR.SOG(SPE).REC.No.93/13-04-001/2025-26, 28 Nov 2025 | https://www.rbi.org.in/Scripts/BS_ViewMasDirections.aspx?id=13136 |
| CA-2013 | Companies Act, 2013 s.177(9)-(10); Companies (Meetings of Board and its Powers) Rules, 2014, Rule 7 (Gazette text); Delhi High Court, W.P.(C) 7051/2020 & 11048/2024, 24 Feb 2026 | | https://thc.nic.in/Central%20Governmental%20Rules/Companies%20(Meetings%20of%20Board%20and%20its%20Powers)%20Rules,%202014.pdf ; https://delhihighcourt.nic.in/app/showFileJudgment/75524022026CW70512020_191800.txt |
| PDS-07 | RBI, Protected Disclosures Scheme for Private Sector and Foreign Banks | RBI/2006-2007/328, DO DBS.FrMC No.BC 5/23.02.011/2006-07, 18 Apr 2007 (text retrieved is the 2007 version) | https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=3427 |
| CKYC-FAQ | CERSAI, CKYCR FAQ; Gazette S.O. 3183(E) of 26 Nov 2015 authorising CERSAI as CKYCR | | https://www.ckycindia.in/ckyc/?r=faq |

## 0. Cross-cutting facts used by many documents

### 0.1 Instrument change: the KYC Master Direction no longer exists (biggest version trap)

On **28 Nov 2025** RBI repealed the *Master Direction – KYC Direction, 2016* ([REPEAL-PPI] para 1; [KYC-25] ¶80) and replaced it with entity-wise Directions. For banks it is the *Reserve Bank of India (Commercial Banks – Know Your Customer) Directions, 2025*, "on an as-is basis" per RBI's consolidation exercise ([KYC-25] ¶80-81 save past actions). References in other RBI instruments (PPI, PA, TReDS, AePS, Domestic Money Transfer) were rewritten the same day ([REPEAL-PPI] annexure). Several RBI documents still quote the old name (the 9 Jun 2025 FAQ; the 21 Apr 2025 minors circular), so a retrieval test can legitimately contain both names.

| Topic | KYC-16 (2016 MD) | KYC-25 (2025 Directions) |
|---|---|---|
| Definitions (OVD, BO, Designated Director, STR) | ¶3 | ¶5 |
| CAP rejection with reasons | ¶11 | ¶18 |
| Third-party reliance | ¶14 | ¶22 |
| CDD individuals (Aadhaar, OVD, PAN) | ¶16 | ¶23 |
| Digital KYC | Annex I | ¶24 |
| Aadhaar OTP e-KYC (non face-to-face) | ¶17 | ¶25 |
| V-CIP | ¶18 | ¶26-27 |
| Small account | ¶23 | ¶28 |
| Branch-to-branch transfer | ¶26 | ¶29 |
| Periodic updation | ¶38 | ¶42 |
| PAN for existing customers | ¶39 | ¶43 |
| EDD non-face-to-face | ¶40 | ¶44 |
| PEP | ¶41 | ¶45 |
| CKYCR | ¶56 | ¶65 |
| UAPA order | Annex II | Annex I (¶56) |
| WMD order | Annex III | Annex II (¶57) |

### 0.2 Key statutory definitions (for CMP and ONB)

- **Suspicious transaction** includes an *attempted* transaction, whether or not in cash, that to a person acting in good faith (a) gives reasonable ground to suspect proceeds of a Schedule offence regardless of value, (b) appears to be of unusual or unjustified complexity, (c) appears to have no economic rationale or bona fide purpose, or (d) gives reasonable ground to suspect terror financing. [RULES r.2(1)(g)]; [KYC-25 ¶5(1)(xviii)].
- **Transaction** includes opening an account, deposits, withdrawals, safe-deposit use, fiduciary relationships, any payment under a contractual obligation and creating a legal person or arrangement [RULES r.2(1)(h)]; [KYC-25 ¶5(1)(xx)].
- **Designated Director**: Board-designated; includes the MD or a whole-time director duly authorised by the Board; **the Principal Officer shall not be the Designated Director** [KYC-25 ¶5(1)(vii), ¶14(3)]. **Principal Officer**: nominated management-level officer responsible for compliance, transaction monitoring and reporting [KYC-25 ¶15]. Names, designations, addresses and contact details of both go to FIU-IND and RBI [KYC-25 ¶14(2), ¶15(2)]; [RULES r.7(1)].
- **Penalty exposure**: Director FIU-IND may warn, direct compliance, call for reports, or impose a monetary penalty of **not less than ₹10,000 but up to ₹1,00,000 for each failure** on the reporting entity, its designated director on the Board or any employee [PMLA s.13(2)]. Each day of delay in reporting, or in rectifying a mis-reported transaction, is a separate violation [RULES r.8(4)]; [KYC-25 ¶54].
- **Safe harbour**: no civil or criminal proceedings against the reporting entity, directors or employees for furnishing information under s.12(1)(b) [PMLA s.14].

### 0.3 Threshold ladder (₹) quoted across the corpus

| Threshold | What it triggers | Operator | Source |
|---|---|---|---|
| ₹50,000 | CDD for an occasional/walk-in transaction (single or connected); international money transfer; PAN and debit-or-cheque-only for DDs, MT/TT, NEFT/IMPS, travellers' cheques, sale of own/third-party products; domestic wire transfer originator info for non-account holders | "equal to or exceeding" (CDD); "₹50,000 and above" (instruments) but "for more than ₹50,000" in ¶21(4) | [KYC-25 ¶21(4)-(6), ¶74(1)(iv), ¶75, ¶77]; [RULES r.9(1)] |
| ₹5 lakh | Cross-border wire transfer report (CBWTR) where origin or destination is India | "more than" | [RULES r.3(1)(E)] |
| ₹10 lakh | CTR single cash transaction; CTR monthly aggregate of integrally connected cash transactions each below ₹10 lakh; NPO receipts (NTR) | "more than" / "exceeds" | [RULES r.3(1)(A),(B),(BA)] |
| ₹50 lakh | Purchase/sale of immovable property registered by the reporting entity (quarterly report) | "fifty lakh rupees or more" | [RULES r.3(1)(F)] |
| ₹1 lakh / ₹50,000 / ₹10,000 | Small account: annual credits / balance / monthly withdrawals+transfers | "does not exceed" | [KYC-25 ¶28]; [RULES r.2(1)(fc)] |
| ₹1 lakh / ₹2 lakh / ₹60,000 | OTP e-KYC account: aggregate deposit balance / annual credits / term loans per year | "shall not exceed" | [KYC-25 ¶25] |

---

# PART A. COMPLIANCE (CMP)

## 1. CMP: AML/CFT Policy

**Rules to encode**
1. Board (or delegated committee) approves a KYC policy with four key elements: Customer Acceptance Policy, Risk Management, Customer Identification Procedures, Monitoring of Transactions [KYC-25 ¶6(1)-(2)]. It must also cover periodic updation, any exceptional measures (recent photograph, physical presence, more frequent updation), the use of OVD/deemed OVD for change of address, updation at any branch [¶6(3)], a Board-approved process for changing the registered mobile number on non-face-to-face accounts, and a Board/Chair-CEO-MD committee policy on correspondent banking (post facto Board approval for new relationships) [¶6(4)].
2. **ML/TF risk assessment** covering clients, geographies, products, services, transactions and channels; documented and proportionate; **reviewed at least annually**; outcome presented to the Board or delegated committee and available to competent authorities [¶10(1)-(3)]; [RULES r.9(13)].
3. Risk-based approach with Board-approved policies, controls and procedures [¶11]. Group-wide programmes for information sharing with safeguards against tipping-off [¶8]; [RULES r.3A].
4. Compliance of the KYC policy via: defined "Senior Management", allocation of responsibility, independent evaluation, concurrent/internal audit, and **quarterly audit notes and compliance to the Audit Committee** [¶12(1)-(5)]. **Decision-making on KYC compliance cannot be outsourced** [¶13].
5. Designated Director and Principal Officer rules (see 0.2); the Principal Officer is not the Designated Director [¶14-15].
6. ML/TF risk assessment **before** launching any new product, practice, delivery mechanism or technology [¶72]. Know-Your-Employee screening, role-specific training [¶79].
7. Branches/subsidiaries abroad: apply the more stringent of RBI and host rules unless local law prohibits, in which case tell RBI; small-account relaxation is not carried abroad [¶4].

**Citations**: [KYC-25] ¶4, 6-15, 72, 79; [PMLA] ss. 11A, 12, 13, 14; [RULES] r.3A, 7, 8, 9(13)-(14).

**Changed over time**
- 28 Nov 2025: 2016 MD → 2025 Directions; paragraph renumbering (0.1).
- RBI cross-reference: ¶11 text "approved by the Board" carries a footnote "Substituted w.e.f. October 1, 2026 consequent to Reserve Bank of India (Commercial Banks – Governance) Amendment Directions, 2026" [KYC-25 fn 3]. The substituted wording itself was not retrievable (UNVERIFIED); a v2 SOP should say "approved by the Board or committee of the Board to which powers have been delegated".
- 6 Nov 2024 (DOR.AML.REC.49/14.01.001/2024-25): CDD applied at **UCIC level** (¶17(6)) per [KYC-16] footnote 40; 14 Aug 2025: CDD for occasional transactions text widened to "equal to or exceeding ₹50,000 ... or any international money transfer operations" and rejection reasons required [AMD-0825 ¶4(ii)-(iii)].

**Edge cases**
1. *Principal Officer also nominated Designated Director* → not permitted [¶14(3)]; correct by Board resolution and re-communicate both names to FIU-IND and RBI.
2. *Vendor's tool auto-decides KYC pass/fail* → decision-making cannot be outsourced [¶13]; the SOP must keep a bank official as decision-maker (cf. rejection review, section 19).
3. *New product launched before ML/TF assessment* → breach of ¶72(1); compliance sign-off is a gate (design note: tie to Compliance new-product approval in [COMP-26 ¶17(11), ¶35]).
4. *Group company asks for customer analysis* → sharing allowed under ¶8 and r.3A but only with safeguards against tipping-off; the confidentiality rule does not stop sharing of unusual-activity analysis [¶54 para 2].
5. *Overseas branch where host law bars the instruction* → inform RBI; adopt the stricter standard otherwise [¶4(1)-(2)].
6. *Risk assessment last reviewed 14 months ago* → violates the "at least annually" review [¶10(2)].
7. *Compliance audit note missed a quarter* → ¶12(5) requires quarterly submission to the Audit Committee.

**Tables**: threshold ladder (0.3); responsibility matrix (Board: approve policy, risk assessment, correspondent policy; Designated Director: overall PMLA Chapter IV compliance; Principal Officer: monitoring and FIU reporting; Audit Committee: quarterly audit notes).

## 2. CMP: CDD & EDD SOP

**Rules to encode**
1. **CDD** = identify and verify customer and beneficial owner from reliable independent sources; understand business, ownership and control; ask whether customer acts for a BO [KYC-25 ¶5(2)(v)]. Triggered at account opening, occasional transaction of ₹50,000 or more (single or apparently connected), or international money transfer [¶21-22 text; RULES r.9(1)].
2. **CIP cases**: account opening; international money transfer for a non-account holder; doubt about authenticity/adequacy of data; third-party product sale, own products, credit card dues, prepaid/travel card sale/reload "for more than ₹50,000"; walk-in at or above ₹50,000; **deliberate structuring below ₹50,000**; never seek introductions [¶21].
3. **Beneficial owner thresholds**: company **more than 10%** of shares/capital/profits or control (right to appoint majority of directors, management/policy control); partnership **more than 10%**; unincorporated association/body of individuals (includes societies) **more than 15%**; trust: author, trustee, beneficiaries with **10% or more**, anyone with ultimate effective control; fall-back to **senior managing official**. Exemption: entity listed on an Indian exchange, or in notified jurisdictions, or subsidiary of such [¶5(1)(iv), ¶38]; [RULES r.9(3)].
4. **Individuals** [¶23]: Aadhaar number (only if seeking s.7 benefit/subsidy or volunteered), or proof of possession of Aadhaar (offline verification where possible), or OVD/e-document, or KYC Identifier with consent; **plus PAN or e-PAN or Form 60**; plus any extra business/financial documents. Aadhaar is not mandatory for KYC [¶23 Expl. 4]; PMLA s.11A(3) bars denial of service for lack of Aadhaar. Redact Aadhaar number where authentication is not required [¶23 Expl. 1].
5. **Sole proprietor**: CDD of proprietor plus any two of eight activity proofs (Udyam, Shops & Establishment, GST/VAT, IEC, ITR etc.); one is enough if two impossible, with contact point verification [¶30-32]. **Company/partnership/trust/association/juridical person** document lists [¶33-37].
6. **Third-party reliance** only with: records obtained immediately (from third party or CKYCR), regulated third party, not in a high-risk jurisdiction, bank retains ultimate responsibility [¶22]; [RULES r.9(2)]. Professional-intermediary pooled accounts: no accounts where client confidentiality blocks disclosure [¶46].
7. **EDD for non-face-to-face onboarding (other than OTP e-KYC)** [¶44]: V-CIP offered first; no alternate mobile numbers linked after CDD (transactions only from the mobile used to open); positive confirmation of current address before operations (letter, contact-point verification, deliverables); PAN obtained and verified; **first transaction a credit from the customer's existing KYC-complied bank account**; categorise as **high risk** with enhanced monitoring until verified face-to-face or by V-CIP.
8. **PEPs** (foreign): senior management approval to open; reasonable measures for source of funds/wealth; enhanced monitoring; existing customer or BO becoming PEP needs senior-management approval to continue; applies to family members and close associates [¶45].
9. **FATF-flagged jurisdictions**: apply proportionate EDD, examine background/purpose, keep written findings available to RBI [¶61].
10. **Risk categories**: low / medium / high, based on identity, status, business, geography, products, channels and transaction types; reasons kept confidential (no tipping-off); **risk categorisation reviewed at least every six months** [¶20, ¶41(1)]. MLM company accounts closely monitored [¶41(2)].
11. **Customer Acceptance**: no anonymous/benami accounts; no account where CDD cannot be applied (consider STR); screen against sanctions lists; verify PAN and GST from issuing authority; CDD at **UCIC** level; all joint holders go through CDD [¶17].
12. Exceptions: where biometric e-KYC cannot be done owing to injury/illness/old age for a s.7 beneficiary, obtain Aadhaar number and identify by offline verification or certified OVD, by an official, with a **centralised exception database** reviewed by audit and open to supervisors [¶23 second proviso]. SHG: CDD of office bearers suffices [¶47]. Foreign students: see section 18.

**Citations**: [KYC-25] ¶5, 17, 20-23, 30-38, 41, 44-47, 61; [RULES] r.9; [PMLA] s.11A, s.12AA (EDD for "specified transactions", information kept five years, s.12AA(4)).

**Changed over time**
| Date | Change | Source |
|---|---|---|
| 20 Apr 2018 | Deleted: relative's OVD as proof of address; six-month deferral of verification for low-risk customers; "simplified procedure" additional document sets | [KYC-16] fns 70-72 |
| 29 May 2019 / 9 Jan 2020 | Aadhaar/e-KYC, digital KYC, equivalent e-document and V-CIP framework introduced | [KYC-16] fns; [AMD-JAN20] |
| 28 Apr 2023, 17 Oct 2023 | Large revision wave (many footnoted paragraphs: CKYCR, UCIC, BO, V-CIP) | [KYC-16] fns |
| 6 Nov 2024 | UCIC-level CDD; KYC updation conveniences | [KYC-16] fns 40, 115-122 |
| 14 Aug 2025 | CDD for occasional transactions and "any international money transfer"; no rejection "without application of mind"; Aadhaar Face Authentication named; liveness not to exclude special-needs persons | [AMD-0825] |
| 29 Dec 2025 | Bank relying on CKYCR download need not re-verify identity/address if the record is current and compliant; the last uploader/updater is responsible | [AMD-1225] |
| 18 Sep 2026 | Certified-copy facility (overseas bank officials, notary, magistrate, judge, embassy) extended from NRI/PIO to **FPIs** | [AMD-0926] |

**Edge cases**
1. *Shareholder holds exactly 10% of a company* → not a BO by ownership: the test is "**more than** 10 percent" [¶5(1)(iv)(a)]. But a trust beneficiary with exactly 10% **is** caught ("10 percent or more" [¶5(1)(iv)(d)]). Unincorporated association threshold is "more than 15 percent".
2. *Walk-in customer sends ₹49,000 three times on one day* → intentional structuring is itself a CIP trigger [¶21(6)]; connected transactions aggregate [¶5(2)(v)]; consider STR.
3. *Customer refuses documents* → do not open the account; consider STR [¶17(2)]; if suspicion exists and CDD would tip the customer off, stop CDD and file STR [¶19].
4. *Existing customer becomes a PEP* → senior-management approval needed to continue [¶45(1)(v)].
5. *Customer's OVD shows New Delhi, he lives in Chennai* → deemed-OVD proof of address (utility bill not older than two months, property tax receipt, PPO, employer allotment letter) now, current-address OVD within **three months** [¶5(1)(xiv)(b)-(c)] (RBI's own illustration).
6. *Aadhaar authentication fails for an elderly s.7 beneficiary* → exception route with centralised exception database [¶23].
7. *CKYCR record downloaded, but document validity lapsed* → fresh documents needed [¶65(10)(iii)].
8. *Domestic politician* → RBI's PEP definition covers only prominent public functions "by a foreign country" [¶45 Expl.]. Treating domestic PEPs as high risk is a Kosha policy choice, not an RBI rule (design note).

**Tables**: BO threshold table (above); non-face-to-face EDD checklist (item 7); risk-category review calendar (≥ every 6 months; periodic updation 2/8/10 years, see section 15).

## 3. CMP: Transaction Monitoring & Alert Handling SOP

**Rules to encode**
1. Ongoing due diligence: transactions must be consistent with knowledge of the customer, business, risk profile and source of funds/wealth [¶39]; [RULES r.9(12)].
2. Monitor at least: large/complex transactions including RTGS and unusual patterns without economic rationale; transactions above thresholds for specific account categories; high turnover inconsistent with balance; third-party cheques/drafts deposited followed by large cash withdrawals [¶40]. AI/ML may be used [¶40].
3. Intensity follows risk category; high-risk accounts more intensively; **risk categorisation reviewed at least every six months**; MLM accounts closely watched; many cheque books, multiple small cash deposits across the country, or many cheques with similar amounts/dates in one company's account are to be **immediately reported to RBI and FIU-IND** [¶41].
4. Software must generate alerts when transactions are inconsistent with the customer's risk categorisation and updated profile [¶55].
5. Wire transfers: required originator/beneficiary data, intermediary/beneficiary duties, reject/suspend rules, ₹50,000 domestic threshold for non-account holders, information within **three working days** of a request, five-year retention [¶74].
6. Alert-to-STR link: a report is made when the Principal Officer is satisfied the transaction is suspicious (see section 5 for 7-working-day clock). **No restriction on account operations merely because an STR was filed** [¶54].
7. **Highly Suspicious Transaction/Account SOP (debit hold)** [¶68, inserted/substituted by AMD-1126; effective **1 Jul 2027 or earlier at the bank's option**; therefore not yet mandatory on 2026-12-05]:
   - identify via objective parameters while avoiding false positives (¶68(1));
   - hold only with a high degree of suspicion of a Schedule offence, financial fraud or terror financing, approval at an appropriately higher level, **no mechanical account-level holds** (¶68(2));
   - notify the account holder promptly if digitally reachable, otherwise by end of day of the next working day, with reasons, removal process, officer contact and request for explanation within **7 calendar days** (¶68(3));
   - decide within **7 calendar days** of receiving the explanation: remove the hold, or continue it and report to the Jurisdictional Police Authority with reasons; no explanation within 7 calendar days = continue and report (¶68(4));
   - notify the decision (¶68(5)); on reporting, conduct EDD (¶68(6)); obey any police/court/tribunal direction (¶68(7));
   - if no direction to continue arrives within **30 calendar days** of the reference, **remove the hold on the 31st day** if EDD is satisfactory; otherwise continue and apply inoperative-account instructions (¶68(8));
   - Nodal Officer(s) (Regional/Zonal/HO), details displayed on website and branches, complaints acknowledged and **resolved within 30 calendar days**, MIS to track (¶68(9));
   - keep debit-hold records (date, release, reasons, correspondence with holder and police) **five years from the date of placing the hold** (¶50(1A)); existing holds to be reviewed for consistency (fn 7).
   - Defined terms: Debit Hold, Highly Suspicious Account/Transaction, Jurisdictional Police Authority (case routed through NCRP-CFCFRMS, else station with jurisdiction over the servicing branch/centre), Money Mule Account, NCRP-CFCFRMS (I4C, MHA) [¶5(2)].

**Citations**: [KYC-25] ¶39-41, 50(1A), 54-55, 68, 74, 5(2); [AMD-1126]; [RULES] r.9(12).

**Changed over time**
- Before 27 Nov 2026 the 2025 Directions contained instructions titled "Operation of Bank Accounts and Money Mules" in ¶68; AMD-1126 states it replaces them with the SOP. The old wording was not retrieved (UNVERIFIED); do not invent its details.
- RBI's press release of 11 Sep 2026 (per a search result, not opened) links the SOP to a Supreme Court order of 4 Aug 2026 (UNVERIFIED).
- Commencement is **1 Jul 2027** in the final text; the Sept 2026 draft proposed 1 Apr 2027 (secondary source, UNVERIFIED). A v1 SOP (pre-SOP, mid-2026) vs v2 (SOP adopted early) is a natural version pair.

**Edge cases**
1. *STR filed on an account* → RBI says do not restrict operations merely on that basis [¶54]; a debit hold is a separate, higher-threshold, approved decision under ¶68.
2. *Customer silent for 7 calendar days after hold* → hold continues and is reported to police with reasons [¶68(4)].
3. *Police silent at 30 days* → hold lifts on **day 31** if EDD satisfactory [¶68(8)] (a numeric edge: day 30 still held, day 31 released).
4. *Hold placed before SOP commenced* → bank may review and align [¶68 fn 7].
5. *Customer cannot be reached digitally* → notify by end of next working day [¶68(3)].
6. *Court order to continue hold arrives on day 12* → comply and notify holder [¶68(7)].
7. *Walk-in structuring just below ₹50,000* → ¶21(6), ¶74(2)(i)(b): establish identity; STR if non-cooperative and suspicious.
8. *Cash deposits that cross ₹10 lakh in a month through many small deposits* → CTR aggregation, see section 5.

**Tables**: debit-hold timeline (T0 hold; notify by T0 or EOD next working day; customer explanation window 7 calendar days; bank decision ≤ 7 calendar days of explanation; police-reference clock 30 calendar days, release on day 31; complaint resolution 30 calendar days; retention 5 years).

## 4. (number unused)

Section 4 is intentionally empty so that numbering matches the working list. Map: CMP 1 AML/CFT, 2 CDD/EDD, 3 Transaction Monitoring, 5 STR/CTR Filing, 6 Sanctions/PEP, 7 Record Retention, 8 Reporting Calendar, 9 Data Localisation, 10 Compliance Testing, 11 Whistleblower; ONB 12 Digital Onboarding, 13 V-CIP, 14 Min-KYC to Full-KYC, 15 Periodic Re-KYC, 16 CKYC, 17 OVD Checklist, 18 NRI, 19 Rejection Handling, 20 Minor Accounts. Section 21 lists UNVERIFIED items; section 22 has notes for authors.

## 5. CMP: STR/CTR Filing to FIU-IND SOP

**Rules to encode**
1. **Reports and thresholds** [RULES r.3(1)]:
   - **CTR**: every cash transaction **of more than ₹10 lakh** (or foreign-currency equivalent) (A); all series of integrally connected cash transactions each below ₹10 lakh **within a month** where the **monthly aggregate exceeds ₹10 lakh** (B).
   - **NTR**: all receipts by non-profit organisations of **more than ₹10 lakh** (BA).
   - **CCR**: cash transactions where forged/counterfeit notes were used as genuine, or a valuable security/document was forged to facilitate the transaction (C).
   - **STR**: all suspicious transactions whether or not in cash, across instruments, channels, collection services, loans, LCs, derivatives (D).
   - **CBWTR**: cross-border wire transfers **of more than ₹5 lakh** where origin or destination is in India (E).
   - Immovable property ≥ ₹50 lakh registered by the reporting entity (F), quarterly.
2. **Timelines**: (A), (B), (BA), (C), (E) **every month by the 15th day of the succeeding month**; (F) quarterly by the 15th of the month after the quarter [RULES r.8(1),(3)]. **STR: furnish promptly; not later than seven working days on being satisfied that the transaction is suspicious** [RULES r.8(2); FIU-FAQ]. Delay of each day, and each day of delay in rectifying a mis-reported transaction, is a separate violation [r.8(4)]; [KYC-25 ¶54].
3. **Who files**: the Principal Officer; names of Designated Director and PO communicated to FIU-IND; PO retains a copy of each report [r.7(1)-(2)]. Registration on the FIU-IND portal (FINnet); reports go through **FINGate 2.0** by (1) interactive web forms (low volume), (2) bulk report preparation app (CSV/JSON; DSC or Aadhaar e-Sign), (3) API-based near-real-time reporting [FIU-FMT §1.2; FIU-FAQ].
4. **Formats (bank)** [FIU-FMT Table 1]: KYC profile individual **KC1**, non-individual **KC2**, simplified KYC for non-customers **KCS1/KCS2**; transactions: cash at ATM **TC1**, cash at branch **TC2**, card transactions **TS11**, cross-border wire **CB1**, counterfeit **CC1**, NEFT/RTGS **TS1**, IMPS **TS2**, UPI **TS3**, wallet **TS6**, general transaction format **GT1**; **GS1** Grounds of Suspicion (STR only). Reports: CTR (TC1/TC2/TS11), CBWTR (CB1/TS11), CCR (CC1), NTR (TS1-3, TC1-2, CB1, TS6, GT1), STR (TS1-3, TC1-2, CB1, TS6, TS7, TS9, TS11, GT1 + GS1).
5. **GS1**: at least one GoS tag mandatory, short queries, **narration up to 20,000 characters**, attachments, summary view [FIU-FMT §1.3]. KYC is mandatory for customer reports except card transaction TS11 and non-customer ATM cash; CCR KYC not mandatory but must be supplied if available [FIU-UM 3.1.1-3.1.2].
6. **Confidentiality / tipping-off**: the fact of maintaining Rule 3 records and furnishing information is confidential (sharing of unusual-activity analysis under group programme still allowed) [r.8(6)]; [PMLA s.12(2)]; [KYC-25 ¶54]. If CDD would tip the customer off, file STR instead of continuing CDD [¶19].
7. **Cannot complete CDD** → consider STR [¶17(2)]. **Attempted** transactions are STR-reportable [r.2(1)(g); PMLA s.12(1)(b) "whether attempted or executed"].
8. Same transaction can be both a CTR item and an STR if it has a suspicious element [FIU-FAQ "Whether a transaction can be reported both under CTR and STR"].

**Citations**: [RULES] r.2(1)(g), 3, 7, 8; [PMLA] ss. 12, 13, 14; [FIU-FAQ]; [FIU-FMT]; [FIU-UM]; [KYC-25] ¶17(2), 19, 52-55.

**Changed over time**
- Reporting platform: FINnet 1.0 Report Generation/Validation Utilities → FINnet 2.0 / FINGate 2.0 with new formats (Reporting Format v1.0 04-May-2021 … v1.14 18-Jun-2024; v1.14 added a Transaction Type field in GT1, two legacy-identifier fields in KC1/KC2 for accounts opened before 2016, SEBI ID in KC2, TS10 mobile number non-mandatory) [FIU-FMT version chart]. [KYC-25 ¶53] still refers to utilities "placed on its website".
- PMLA s.12 substituted by Act 2 of 2013 w.e.f. 15-02-2013 (added "whether attempted or executed", record-keeping periods) [PMLA fn 1]; s.12(1)(c),(d) omitted w.e.f. 25-07-2019.
- Rule 8 STR wording: the Rule text says "promptly"; the **seven-working-day** outer limit comes from FIU-IND's FAQ. An older RBI circular to NBFCs spoke of "7 days of arriving at a conclusion" (secondary snippet, UNVERIFIED); do not mix the two phrasings.
- Cash-report rule history before the current text (e.g. when the monthly-aggregate limb was added) is **UNVERIFIED**.

**Edge cases**
1. *Cash deposit of exactly ₹10,00,000* → not a CTR: the rule says "more than ten lakh" [r.3(1)(A)]. ₹10,00,001 is.
2. *Five cash deposits of ₹2.5 lakh in one month in one account* → each below ₹10 lakh, aggregate ₹12.5 lakh exceeds ₹10 lakh; report under r.3(1)(B) by the 15th of next month (the Rules say "integrally connected"; how a bank defines connected, per account/customer/UCIC, is a policy choice: design note).
3. *Customer attempts a large cash deposit, then abandons it when asked for PAN* → attempted transaction; STR assessment required [r.2(1)(g)]; Principal Officer decides within the 7-working-day clock from satisfaction.
4. *Counterfeit note found in a ₹5,000 deposit* → CCR, even though no CTR threshold is crossed [r.3(1)(C)]; KYC optional but supply if known.
5. *NPO receives ₹12 lakh by UPI/NEFT* → NTR (not cash-only): "all transactions involving receipts by non-profit organisations" [r.3(1)(BA)]; NPO must be registered on NITI Aayog DARPAN portal by the bank [¶51].
6. *Outward remittance of ₹4.9 lakh then ₹0.3 lakh* → single CBWTR threshold "more than five lakh" per wire transfer; aggregation is not stated in the rule (UNVERIFIED how FIU treats splitting).
7. *Cash deposit of ₹11 lakh that is also suspicious* → reported in the monthly CTR **and** as an STR [FIU-FAQ].
8. *15th falls on a Sunday or bank holiday* → rule says "by the 15th day"; I found no holiday carry-over in the text (UNVERIFIED); safest SOP wording is "file by the last working day before the 15th" (design note).
9. *Account is frozen under UAPA/WMD order* → report to FIU-IND and notify the nodal officer; STR must cover all transactions carried out **or attempted** [UAPA-ORD (as in KYC-16 Annex II ¶5.1(v))] (see section 6).
10. *Rectifying a mis-reported transaction* → each day of delay beyond the limit is a separate violation [r.8(4)].

**Tables**

| Report | Trigger | Due | Formats | KYC required |
|---|---|---|---|---|
| CTR | cash > ₹10 lakh, or connected series in a month > ₹10 lakh | 15th of next month | KC1/KC2, TC1, TC2, (TS11) | Yes (not for TS11 / non-customer ATM) |
| CCR | counterfeit/forged use | 15th of next month | CC1 (+KYC if available) | Optional |
| NTR | NPO receipts > ₹10 lakh | 15th of next month | TS1-3, TC1-2, CB1, TS6, GT1 | Yes |
| CBWTR | cross-border > ₹5 lakh | 15th of next month | CB1 (TS11 for cards) | Yes (not for TS11) |
| STR | suspicion (incl. attempted) | promptly; ≤ 7 working days from being satisfied | TS1-3, TC1-2, CB1, TS6, TS7, TS9, TS11, GT1 + GS1 | Yes |
| Property (if applicable) | ≥ ₹50 lakh registered | 15th of month after quarter | | |

## 6. CMP: Sanctions & PEP Screening SOP

**Rules to encode**
1. **Screening duty at onboarding** – the identity must not match any name on the sanctions lists in Chapter IX [KYC-25 ¶17(9)]; V-CIP workflow must factor "name appears in a negative list" [¶27(2)(v)]; encouraged to use name-screening technology [¶62].
2. **Lists and cadence** – bank verifies **every day**: UNSC ISIL (Da'esh) & Al-Qaida Sanctions List (resolutions 1267/1989/2253), Taliban Sanctions List (1988), and the Schedules to the Prevention and Suppression of Terrorism (Implementation of Security Council Resolutions) Order, 2007 [¶56(1)-(2)]; **UNSCR 1718 DPRK list daily** [¶58]; other UNSCRs and the First and Fourth Schedules to UAPA [¶59]; designated list under WMD Act s.12A published on the FIU-India portal [¶57(6)].
3. **UAPA s.51A** – accounts resembling listed persons are reported to **FIU-IND in addition to MHA**; follow the Order of 2 Feb 2021 strictly [¶56(3)-(4)]. Under that order: check on given parameters; on a match inform the Central Nodal Officer (MHA CTCR) immediately by fax, post and email, with copy to State Nodal Officer and the regulator/FIU-IND; where the match is **beyond doubt** prevent the person from transacting; file an **STR covering all transactions carried out or attempted** [UAPA-ORD ¶5.1 as reproduced in KYC-16 Annex II]; freezing order is issued by the Central Nodal Officer **without prior notice**. Individuals/entities whose freeze is disputed apply to the bank, which forwards the application to the nodal officer within two working days (WMD order ¶7.2 mirrors this).
4. **WMD Act s.12A** (Order dated 1 Sep 2023) – do **not** carry out a transaction if particulars match the designated list; check at establishing a relationship and periodically; on a match immediately inform the **Central Nodal Officer (Director FIU-India)** with full particulars, copy to the State Nodal Officer and RBI; if funds are beyond doubt covered, prevent transactions and inform CNO by email, fax and post without delay; unfreezing requests forwarded to CNO within **two working days** [KYC-25 ¶57(2)-(9)].
5. **FATF** statements circulated by RBI drive EDD; examine and document background/purpose for such jurisdictions [¶61].
6. **Cross-border wires**: do not process cross-border transactions of designated persons/entities [¶74(3)(ii)].
7. **PEPs**: see section 2 item 8 [¶45].
8. Countermeasures when called upon by international bodies accepted by the Government [¶60].

**Citations**: [KYC-25] ¶17(9), 27(2)(v), 45, 56-62, 74(3)(ii), Annex I and II; [UAPA-ORD]; [WMD-ORD].

**Changed over time**
- UAPA procedure dated 2 Feb 2021 was reissued with corrigenda 15 Mar 2023, 29 Aug 2023 and 22 Apr 2024 ([KYC-16] header of Annex II).
- WMD Act s.12A procedure: Order of 1 Sep 2023 (added to the KYC MD in the 2023 revision wave; [KYC-16] ¶(a) "Annex III").
- 2016 MD → 2025 Directions: UAPA Annex II → Annex I; WMD Annex III → Annex II.
- 2025 text added the technology encouragement for name screening [¶62] (present in [KYC-25]; I did not diff its first appearance, UNVERIFIED).

**Edge cases**
1. *Name hit against UN list, DOB and nationality differ (probable false positive)* → "resembling" accounts are reported to FIU-IND and MHA [¶56(3)] even before the match is "beyond doubt"; only when beyond doubt may the bank block the customer [UAPA-ORD ¶5.1(iv)]. SOP: report-with-reasoning first, never silently dismiss a partial match (design note based on the rule).
2. *List updated after onboarding* → daily re-screening of the whole book is required because additions, deletions and changes must be taken into account [¶56(2), ¶58].
3. *Designated person attempts a transaction but is not a customer* → do not carry it out, and report; an STR covers attempted transactions.
4. *Freeze order received* → issued without prior notice; do not alert the customer; confidentiality [r.8(6)].
5. *Customer asks for release of funds for basic expenses* → the UAPA order allows access for basic expenses after MEA notification to the UNSC and absence of a negative decision within **48 hours** (para 10.1(a) of the UAPA order as in KYC-16 Annex II); the bank forwards applications, it does not decide.
6. *PEP's family member opens account* → PEP rules apply to family members and close associates [¶45(2)].
7. *Beneficial owner (not the customer) is a PEP or listed* → BO is covered by the PEP rule ("whether as customer or beneficial owner") [¶45(1)] and screening.
8. *Existing-customer name on the WMD list found during the periodic check* → inform CNO immediately; copy to State Nodal Officer and RBI [¶57(4)].

**Tables**: screening lists and cadence (UNSC 1267/1989/2253, 1988, 1718, 2007 Order schedules, UAPA schedules: daily; WMD designated list: at onboarding and periodically; FATF statements: as circulated).

## 7. CMP: Record Retention Policy (PMLA)

**Rules to encode**
1. **Transaction records**: maintain all necessary records of transactions, domestic and international, for **at least five years from the date of the transaction** [PMLA s.12(3); KYC-25 ¶50(1)]; records must let a single transaction be reconstructed (nature, amount and currency, date, parties) [PMLA s.12(1)(a); RULES r.4; KYC-25 ¶50(5)].
2. **Identification records**: documents evidencing identity of clients and BOs, account files and business correspondence for **five years after the business relationship has ended or the account has been closed, whichever is later** [PMLA s.12(1)(e), s.12(4); KYC-25 ¶50(2)]. "Identification records" include updated identification data, account files, business correspondence and results of any analysis [¶50 Expl.; RULES r.10 Expl.].
3. Make identification records and transaction data available swiftly to competent authorities; retrievable easily and quickly; hard or soft format [¶50(3),(6),(7)].
4. Keep a **physical copy** of identity records after filing the electronic copy with CKYCR [RULES r.10(1)].
5. **NPO customers**: register on NITI Aayog DARPAN; keep that registration record **five years after relationship ended or account closed, whichever is later** [¶51; RULES r.9(9A)].
6. **EDD information** under PMLA s.12AA kept five years from the transaction date [PMLA s.12AA(4)].
7. **Debit-hold records**: five years from the date of placing the hold [¶50(1A), from 1 Jul 2027 or earlier adoption].
8. **Wire-transfer** information received by an intermediary bank where technical limits prevent passing it on: keep at least five years [¶74(2)(ii)(b)]; complete wire information per ¶50 [¶74(3)(iii)].
9. **V-CIP**: entire data and recordings stored in India, time-stamped, searchable; activity log with the official's credentials preserved; the general retention rules apply [¶27(3)].
10. **Legal hold**: original records that are the subject of legal proceedings are preserved until final disposal, notwithstanding the Banking Companies (Period of Preservation of Records) Rules, 1985 [MISC-25 ¶44]. Records on accounts credited to the Depositor Education and Awareness Fund: at least five years from the date of refund [MISC-25 ¶31].
11. STR/CTR copies are retained by the Principal Officer for official record [RULES r.7(2)].

**Citations**: [PMLA] s.12, 12AA; [RULES] r.4, 7(2), 9(9A), 10; [KYC-25] ¶27(3), 50, 51, 74; [MISC-25] ¶31, 44; Banking Companies (Period of Preservation of Records) Rules, 1985 (schedule not retrieved, UNVERIFIED).

**Changed over time**
- Section 12 of the Act was substituted w.e.f. 15-02-2013 ([PMLA] fn 1). An earlier ten-year period for transaction records is quoted in a 2009 RBI KYC circular (found only as a search snippet; **UNVERIFIED**; if used, label it as "pre-2013 practice" and not as current).
- FIU-FAQ still says "minimum period of five years".
- [KYC-25 ¶50(1A)] debit-hold retention is new (27 Nov 2026).

**Edge cases**
1. *Account closed 1 Mar 2027 (relationship ended earlier, 1 Jan 2027)* → identity records kept five years from the **later** of relationship end and account closure (i.e. to 1 Mar 2032) [s.12(4)].
2. *Transaction in 2022 on a still-open account* → transaction record clock runs from the transaction date (to 2027) but the identity record clock has not started [s.12(3)-(4)].
3. *Customer migrated to another branch* → KYC stays valid if full KYC done and not due for updation [¶29]; records follow the account.
4. *Court case on a closed account* → hold originals until final disposal even after five years [MISC-25 ¶44].
5. *Digital KYC / V-CIP video* → India-located storage; time-stamped; activity log preserved [¶27(3)].
6. *Rejected applicant* → the Directions do not give a retention period for applications that never became relationships; any period is a Kosha policy decision (design note; DPDP Act interplay not researched, UNVERIFIED).
7. *Record of analysis behind a decision not to file an STR* → falls under "results of any analysis undertaken" in the identification-records explanation [¶50 Expl.]; keep it.

**Tables**: retention matrix (record class / trigger date / minimum period / source): transactions / transaction date / 5 yrs / s.12(3); identity & account files / later of end of relationship or account closure / 5 yrs / s.12(4); NPO DARPAN record / same / 5 yrs / ¶51; debit hold / placing date / 5 yrs / ¶50(1A); EDD under s.12AA / transaction date / 5 yrs / s.12AA(4); intermediary wire info / receipt / ≥ 5 yrs / ¶74(2)(ii)(b); DEA Fund refund records / refund date / ≥ 5 yrs / MISC-25 ¶31.

## 8. CMP: Regulatory Reporting Calendar

Every row is limited to obligations I could source. Calendar-year dates assume the bank is not given extensions.

| Cadence | Due | Obligation | Source |
|---|---|---|---|
| Daily | each day | Verify UNSC (1267/1989/2253, 1988), 1718 DPRK and 2007-Order schedule lists for additions/deletions | KYC-25 ¶56(2), ¶58 |
| Daily/continuous | | Transaction monitoring alerts; V-CIP concurrent audit before account becomes operational | KYC-25 ¶55, ¶27(2)(xv) |
| Per event | promptly; ≤ 7 working days from being satisfied | STR to FIU-IND | RULES r.8(2); FIU-FAQ |
| Per event | immediately | Match with UAPA list / WMD designated list to Central Nodal Officer, State Nodal Officer, regulator/FIU-IND | KYC-25 ¶56-57 |
| Per event | within 2 working days of receipt | Forward customer's unfreezing application (WMD order ¶7.2) | KYC-25 ¶57(9) |
| Per event | within 10 days of account opening | Upload KYC record to CKYCR | RULES r.9(1A); KYC-25 ¶65(2) |
| Per event | within 7 days of obtaining updated KYC | Upload update to CKYCR | RULES r.9(1D); KYC-25 ¶65(8) |
| Per event | within 30 days (customer duty) | Customer to furnish updated documents; bank to acknowledge | RULES r.9(9B); KYC-25 ¶42(6); KYC-FAQ Q32 |
| Per event | within 2 months | Positive confirmation of declared new address (periodic updation) | KYC-25 ¶42(3)(ii) |
| Per event | within 3 months | Customer submits OVD with current address after deemed-OVD onboarding | KYC-25 ¶5(1)(xiv)(c) |
| Per event | EOD next working day / 7 days / 7 days / 30 days | Debit-hold SOP steps | KYC-25 ¶68 (from 1 Jul 2027) |
| Monthly | **15th of succeeding month** | CTR, CCR, NTR, CBWTR to FIU-IND via FINGate 2.0 | RULES r.8(1) |
| Quarterly | 15th of month after quarter | Immovable-property transactions ≥ ₹50 lakh (if the bank registers them) | RULES r.8(3) |
| Quarterly | each quarter | Audit notes and KYC/AML compliance to the Audit Committee; Board/ACB review of Compliance function; ACB one-to-one with CCO (if CCO reports to CEO); CCO to meet RBI | KYC-25 ¶12(5); COMP-26 ¶9, ¶65, ¶73 |
| Half-yearly | at least every 6 months | Review of customer risk categorisation | KYC-25 ¶41(1) |
| Annual | | Review of ML/TF risk assessment; Board review of Compliance Policy; annual compliance risk assessment/review | KYC-25 ¶10(2); COMP-26 ¶7, ¶47, ¶71(3) |
| Annual | 31 May (historic Form 61B date) | FATCA/CRS statement of reportable accounts (Form 61B, or NIL), digital signature of the Designated Director; High-Level Monitoring Committee under the Designated Director | KYC-25 ¶66; **date and the 2026 form name UNVERIFIED** (a search summary says Form 166 replaced Form 61B from 1 Apr 2026 under Income-tax Rules 2026) |
| Triennial | every 3 years | Independent external review of Compliance quality assurance programme | COMP-26 ¶53 |
| Periodic | 2 / 8 / 10 years | Periodic KYC updation (high / medium / low risk) with 3 advance intimations and 3 reminders | KYC-25 ¶42 |
| Periodic | first 6 months | Intensive monitoring of new products' compliance risk | COMP-26 ¶35 |
| One-off history | 15 Oct 2018 / 31 Dec 2018 | Payment-data localisation compliance report / Board-approved System Audit Report | PD-2018 ¶2(ii)-(iii) |
| One-off history | 1 Jan 2026 | Deadline to implement advance intimations/reminders for periodic updation | KYC-25 ¶42(7); AMD-0625 |
| One-off history | 30 Jun 2026 | Low-risk updation grace date ("one year of falling due or up to 30 June 2026, whichever is later") | KYC-25 ¶42(2) |
| One-off future | 1 Jul 2027 (or earlier) | Debit-hold SOP commencement | AMD-1126 |
| One-off future | 1 Jan 2027 | RBI Governance Directions second amendment (CCO references) per a search summary, **UNVERIFIED** | |

## 9. CMP: Payment Data Localisation Policy

**Rules to encode**
1. All system providers must ensure the **entire data relating to payment systems operated by them is stored in a system only in India**, including full end-to-end transaction details/information collected, carried or processed as part of the message/payment instruction. For the **foreign leg** of a transaction the data may also be stored in the foreign country if required [PD-2018 ¶2(i)].
2. Compliance was due within six months, reported to RBI by **15 Oct 2018**; a **System Audit Report by a CERT-In empanelled auditor, approved by the Board, by 31 Dec 2018** [PD-2018 ¶2(ii)-(iii)].
3. **Scope** – all authorised payment system providers; banks as operators or participants (RTGS, NEFT, CCIL, NPCI, card schemes); also third parties in the chain: system participants, service providers, intermediaries, payment gateways, third-party vendors. Responsibility sits with the authorised/approved entity [PD-FAQ Q1].
4. **What counts**: customer data (name, mobile, email, Aadhaar, PAN), payment-sensitive data (customer and beneficiary account details), payment credentials (OTP, PIN, passwords), transaction data (originating/destination system information, reference, timestamp, amount) [PD-FAQ Q3].
5. **Processing abroad is allowed** but data must be **deleted abroad and brought back to India not later than one business day or 24 hours from payment processing, whichever is earlier**; post-processing activities such as settlement abroad must be near-real-time and data stored only in India; chargebacks etc. access data in India [PD-FAQ Q5-6].
6. **Cross-border** transactions: a copy of the domestic component may also be stored abroad [PD-FAQ Q4].
7. Sharing with an overseas regulator needs due approval of RBI [PD-FAQ Q7]. SAR scope includes data storage, database maintenance, backup/restoration, data security [PD-FAQ Q8]. Banks (especially foreign banks) earlier permitted to store banking data abroad may continue, but domestic payment data stays in India [PD-FAQ Q9].

**Citations**: [PD-2018]; [PD-FAQ]; issued under s.10(2) read with s.18, Payment and Settlement Systems Act, 2007.

**Changed over time**: I found no repeal or consolidation notice for the 6 Apr 2018 circular (UNVERIFIED that none exists). The FAQ page carries no date; a search summary dated it 26 Jun 2019 (UNVERIFIED). **Trap:** RBI issued a *different* circular on 6 Apr 2018 that the Supreme Court set aside on 4 Mar 2020 in W.P.(C) 528 of 2018 (*Internet and Mobile Association of India v. RBI*); [MISC-25 ¶46] tells banks not to quote it. (That it concerned virtual currencies is from memory, UNVERIFIED.) Storage-of-payment-data is **not** that circular.

**Edge cases**
1. *Card network processes a transaction in Singapore* → delete abroad and return within one business day or 24 hours, whichever is earlier [PD-FAQ Q5].
2. *Chargeback team abroad needs history* → access from India-hosted system; no retention abroad [PD-FAQ Q5-6].
3. *Cross-border remittance with an India leg* → keep a copy of the domestic component abroad if needed; the Indian copy remains primary [PD-FAQ Q4].
4. *Cloud vendor stores logs containing Aadhaar/PAN in an overseas region* → customer data is within "payment data"; storage abroad breaches ¶2(i) [PD-FAQ Q3].
5. *Foreign regulator requests data* → needs RBI approval [PD-FAQ Q7].
6. *Subcontractor (payment gateway) breach* → responsibility is the authorised entity's [PD-FAQ Q1].
7. *Settlement file processed abroad overnight* → "near real time", not batch next-day [PD-FAQ Q5].

**Tables**: data categories and rule: stored in India / processing abroad allowed with 1-business-day-or-24-hour return / copy abroad for foreign leg only.

## 10. CMP: Compliance Testing Charter

**Rules to encode** (v2 source: [COMP-26], Directions of 31 Jul 2026)
1. **Board** has overall responsibility; approves Compliance Policy and reviews it **at least annually**; **Board/ACB reviews the Compliance function quarterly**, with a detailed annual review; CCO is an invitee; Compliance and Internal Audit kept separate [¶6-10].
2. **Senior management**: MD & CEO ensures an independent Compliance function; annual identification/assessment of main compliance risks; quarterly and annual reviews to Board/ACB; prompt reporting of material failure [¶11-14].
3. **Policy contents**: independent Compliance Department at Head Office headed by CCO; units in controlling offices and branches; independence from Internal Audit; monitoring mechanism for compliance testing; approval of **all new processes and products** by Compliance before launch; right to disclose findings to Board/ACB [¶15-17].
4. **Testing**: Compliance must monitor and test compliance by **sufficient and representative compliance testing** and place results before Board/ACB/MD & CEO [¶39]; risk-based Compliance programme and plan with testing and review structures [¶31]; vet circulars before dissemination [¶33]; measure compliance risk with indicators [¶40]; compliance staff **never given audit/inspection duty** [¶24]; checklist on compliance in inspection reports [¶32]; all new products intensively monitored for the **first six months** [¶35]; MAP/RMP points closed before next supervisory cycle [¶46].
5. **Annual review contents**: failures and losses, major regulatory guidelines and steps, independence, scope, internal controls, fair practice codes, progress on audit/RBI findings, next-year strategy [¶47]; optional monthly position report [¶48].
6. **Quality assurance and improvement programme**, external independent review **at least once in three years** [¶53]; Compliance is itself subject to Internal Audit [¶54].
7. **CCO**: selected via Board-constituted selection committee, fit-and-proper; no pending vigilance case/adverse RBI observation; **age not more than 55 at appointment** (proviso: continuous association with Compliance function); at least 15 years' experience, ≥ 5 in audit/finance/compliance/legal/risk; **minimum fixed tenure three years**; removal earlier only in exceptional circumstances with explicit prior Board approval; prior intimation to RBI's Senior Supervisory Manager before appointment or premature removal; rank preferably GM-equivalent, not below two levels from MD & CEO; direct reporting to MD & CEO and/or Board/ACB; if reporting to CEO, ACB meets CCO quarterly one-to-one without management; no business targets; no dual-hatting (AML officer role allowed in proportionate banks); only advisory role on conflicting committees; member of new-product committee; nodal contact for RBI and participant in quarterly RBI discussions [¶55-73].
8. **Technology**: enterprise-wide workflow tool with escalation, recording of approval for deviations or delays, unified dashboard for senior management [¶74-75].
9. KYC overlay: independent evaluation, concurrent/internal audit, quarterly audit notes to the Audit Committee [KYC-25 ¶12].

**Citations**: [COMP-26] ¶6-75; [COMP-20] ¶2.1-2.14; [KYC-25] ¶12-13.

**Changed over time (v1 = COMP-20 11 Sep 2020; v2 = COMP-26 31 Jul 2026)**
| Item | 2020 circular | 2026 Directions |
|---|---|---|
| Instrument | circular to SCBs (excl. RRBs), LABs, SFBs, payments banks, "supplements" 2007 and 2015 guidance | Entity-wise Directions per class (this one: commercial banks), repeals earlier compliance instructions via circular DoS.CO.PPG.66/11.01.005/2026-27 |
| CCO age | "Not more than 55 years" | 55 at appointment, with a proviso for continuous association with Compliance function [¶58] |
| Reporting of CCO changes | prior intimation to "Department of Supervision, RBI, Central Office, Mumbai" | prior intimation to the "Senior Supervisory Manager of the RBI" [¶70] |
| Rank | "not below two levels from the CEO" | "not below two levels from the MD & CEO" [¶63] |
| Policy review | "at least once a year" [2.1] | same, Board reviews at least annually [¶7] |
| External QA review | "at least once in three years" [2.1] | same [¶53] |
| Structure and staffing | not detailed in the 2020 circular | Compliance Department at HO, designated compliance officials, staffing/succession planning, technology dashboard [¶21-29, ¶74] |

**Edge cases**
1. *CCO is 56 at proposed appointment but has been continuously in Compliance since age 50* → eligible under ¶58 proviso (2020 text would have disqualified; version trap).
2. *CCO resigns after 18 months* → tenure is a minimum of three years; premature removal/transfer needs Board approval, not resignation; RBI to be informed in advance [¶61-62, ¶70].
3. *CCO also AML Principal Officer* → permitted where proportionality justifies it [¶67]; but the PO cannot be the Designated Director [KYC-25 ¶14(3)].
4. *Compliance officer asked to conduct a branch audit* → not allowed; compliance staff must not do audit/inspection [¶24].
5. *CCO sits on the credit sanction committee* → advisory only, no voting [¶68].
6. *Foreign bank branch* → Regional/Head Office Compliance treated as Board equivalent [¶56, ¶65 provisos].
7. *New product live for 4 months* → still within the six-month intensive-monitoring window [¶35].

**Tables**: testing calendar: quarterly (Board/ACB review, ACB-CCO one-to-one, RBI meeting), annual (policy review, compliance risk assessment, annual review), 3-yearly (external QA review), per-product (pre-launch approval; 6-month intensive monitoring).

## 11. CMP: Whistleblower Policy

**Rules to encode**
1. **Companies Act, 2013 s.177(9)**: every listed company and prescribed classes must establish a vigil mechanism for directors and employees to report genuine concerns. **s.177(10)**: adequate safeguards against victimisation, and direct access to the Chairperson of the Audit Committee "in appropriate or exceptional cases" (as quoted in the Delhi High Court judgment).
2. **Rule 7, Companies (Meetings of Board and its Powers) Rules, 2014**: applies to every listed company and to (a) companies accepting deposits from the public, (b) companies that have **borrowed money from banks and public financial institutions in excess of ₹50 crore**. Audit-committee companies oversee it through the committee, with recusal on conflict; others nominate a director; safeguards against victimisation with direct access to the Audit Committee Chair (or nominated director) in exceptional cases; **repeated frivolous complaints** may attract action including reprimand [r.7(1)-(5)].
3. **RBI Protected Disclosures Scheme (private sector and foreign banks)** (2007 text): complaints on corruption, misuse of office, criminal offences, suspected/actual fraud, failure to comply with RBI Act/BR Act, acts causing loss or loss of reputation; complainants may be employees, customers, stakeholders, NGOs, public; **anonymous/pseudonymous complaints not entertained**; RBI keeps identity secret; complaint in closed envelope to the Chief General Manager, Department of Banking Supervision, Fraud Monitoring Cell, Mumbai, superscribed "Complaint under Protected Disclosures Scheme for Banks"; **no acknowledgement** by RBI to protect identity; victimised person can apply to RBI; RBI can direct the bank to prevent adverse personnel action; the scheme is in addition to internal grievance mechanisms [PDS-07 ¶2.1-2.7, 3.1-3.13].
4. **PMLA s.14** safe harbour covers staff who furnish reports to FIU-IND; tipping-off prohibited [PMLA s.14; RULES r.8(6)].
5. **SEBI LODR Regulation 22(1)** is cited in the Delhi High Court judgment as the listed-company counterpart (text not fetched, UNVERIFIED).

**Citations**: [CA-2013]; [PDS-07]; [PMLA] s.14; [RULES] r.8(6).

**Changed over time**
- 24 Feb 2026, Delhi High Court (W.P.(C) 7051/2020 & 11048/2024), challenge to s.177(9)-(10), Rule 7(1),(4) and LODR Reg. 22(1): petitions **disposed of** without striking down; MCA directed to run a stakeholder consultation on extending vigil mechanisms to other classes of companies and decide within a reasonable period. So the provisions remain in force; a v2 policy could note a possible future extension.
- PDS-07: I retrieved the 2007 text; later revisions (if any) were not found (UNVERIFIED). Department names may have changed.

**Edge cases**
1. *Complaint is against the Audit Committee Chair* → Rule 7(2) recusal where a member has a conflict; route to another member/nominated director (design note).
2. *Anonymous complaint received internally* → RBI's scheme excludes anonymous complaints; whether the internal policy accepts them is a company choice (the Companies Act text does not forbid it).
3. *Employee sends the same concern to RBI and internal vigil mechanism* → both can run; the scheme is "in addition to" internal mechanisms, but RBI's secrecy applies only to complaints received under the scheme [PDS-07 ¶3.11].
4. *Repeated frivolous complaints by one employee* → action up to reprimand under Rule 7(5); under the RBI scheme the bank may act only after being advised by RBI and after giving a hearing [PDS-07 ¶2.6].
5. *Whistleblower alleges AML tipping-off by a branch head* → Principal Officer notified; STR/FIU obligations independent of the vigil outcome (design note; r.8(6)).
6. *Bank is not listed and has no public deposits/₹50 crore borrowing test met* → Rule 7 may not apply; whether a **banking company** is within clause (a) ("deposits from the public") is **UNVERIFIED**; many banks adopt a policy anyway.
7. *Retaliation (demotion) after complaint* → complainant may apply to RBI for redress; RBI may issue directions to the bank [PDS-07 ¶3.9-3.10].

**Tables**: channel matrix (internal vigil: Audit Committee Chair direct access; RBI PDS: CGM Fraud Monitoring Cell, non-anonymous, no acknowledgement; FIU-IND: STR).

---

# PART B. ONBOARDING / KYC (ONB)

## 12. ONB: Digital Onboarding SOP

**Rules to encode**
1. **Onboarding modes** [KYC-FAQ Q13]: face-to-face (branch; e-KYC OTP or biometric; offline Aadhaar verification; certified OVD; Digital KYC; **V-CIP is treated on par with face-to-face**); non-face-to-face (Aadhaar OTP e-KYC; digital channels such as CKYCR, DigiLocker, equivalent e-document; certified copies by additional certifiers for NRIs/PIOs). All modes available to persons with disabilities [FAQ Q33].
2. **Aadhaar OTP e-KYC non-face-to-face account limits** [¶25]: explicit consent; alerts/OTPs only to the Aadhaar-registered mobile; Board-approved process for mobile-number change; **aggregate deposit balance ≤ ₹1 lakh; credits ≤ ₹2 lakh per financial year; term loans only, ≤ ₹60,000 a year**; must be converted by full CDD or V-CIP **within one year**, else deposit accounts closed immediately and borrowal accounts get no further debits; declaration that no other OTP-based account exists with any RE; CKYC upload must flag OTP-based; other REs must not rely on such records for opening accounts; alerts for non-compliance.
3. **Digital KYC process** [¶24]: bank's own authenticated app; login by ID/password or live/time OTP; live photo of customer embedded in CAF with watermark (CAF number, GPS coordinates, official's name, employee code, DD:MM:YYYY and HH:MM:SS); **white background, no other person in frame**; live photo of original OVD (placed horizontally, captured vertically from above, no tilt); OTP to **customer's own mobile** as signature (family mobile allowed if the customer has none and it is recorded; **never the authorised officer's number**); officer's own OTP-verified declaration with officer's live photo; transaction/reference id shared; CAF digitally signed by officer; BC may be used.
4. **Aadhaar handling**: authenticate via UIDAI e-KYC when the number is submitted; if customer wants a current address different from CIDR, **self-declaration** is enough; offline verification where proof of possession is submitted; **redact/black out Aadhaar number** where authentication isn't required; biometric e-KYC (incl. Aadhaar Face Authentication) can be done by bank official, BC or business facilitator [¶23 provisos, Expl. 1-3]. PMLA s.11A(4): neither core biometric information nor Aadhaar number is stored when authentication/offline verification is used (cf. project invariant of vault token plus last four digits; the vault mechanism is not in the sources I read, UNVERIFIED).
5. **PAN**: obtained and **verified from the issuing authority**; Form 60 if no PAN; e-PAN/e-documents are digitally-signature verified [¶17(10)-(11), ¶23].
6. **CKYCR first**: seek KYC Identifier, retrieve with explicit consent, no fresh documents unless data changed/incomplete/non-compliant, validity lapsed or bank needs more for identity/address/EDD/risk profile [¶65(10); KYC-FAQ Q16, Q18]. UCIC-level CDD; no fresh CDD for an existing KYC-compliant customer opening another account [¶17(6)].
7. **EDD for non-face-to-face (non-OTP-e-KYC) onboarding**: see section 2 item 7.
8. Do not seek introductions [¶21(7)]; PAN verification for every account; sanctions screening before activation [¶17(9)].

**Citations**: [KYC-25] ¶17, 21-25, 44, 65; [KYC-FAQ] Q13-18, Q33; [PMLA] s.11A; [RULES] r.9(4), (15), (16), (19), Annex 1.

**Changed over time**
- 9 Jan 2020: digital KYC and V-CIP introduced; "equivalent e-document" defined [AMD-JAN20].
- 14 Aug 2025: Aadhaar Face Authentication included in the biometric explanation [AMD-0825 ¶4(iv)].
- 28 Nov 2025: Digital KYC moved from Annex I to ¶24 [REPEAL-PPI annexure; KYC-25 ¶24].
- 29 Dec 2025: reliance on CKYCR downloads (section 16).

**Edge cases**
1. *Customer wants to open with Aadhaar but lives at another address* → self-declaration of current address is accepted in the Aadhaar-authentication route [¶23(i)]; no positive confirmation needed in the OTP periodic-updation route [¶42(3)(vii)], but EDD ¶44(3) requires positive confirmation before operations for non-OTP non-face-to-face onboarding.
2. *OTP e-KYC account reaches ₹1 lakh balance* → "cease the account's operation until CDD completed" [¶25(3)]; credits above ₹2 lakh in the year are not allowed [¶25(4)].
3. *OTP account at day 366* → deposit account is to be closed immediately; borrowal accounts get no further debits [¶25(7)].
4. *Customer has an OTP-based account at another bank* → declaration required that no other such account exists; the second bank cannot rely on the first bank's CKYC record flagged "O" [¶25(8)].
5. *Customer's mobile number changes after account opened by OTP e-KYC* → Board-approved due diligence; alerts only to the Aadhaar-linked number meanwhile [¶25(2), ¶6(4)(i)].
6. *Official uses own registered number to complete customer OTP signature* → forbidden; system must check [¶24(9)].
7. *Customer is a person with disability or special needs* → liveness not to exclude; no facial gesture required [¶27(1)(v) Expl.; FAQ Q20, Q33].
8. *Aadhaar number visible in the uploaded document* → redact/black out when authentication is not required [¶23 Expl. 1].

**Tables**: onboarding-path matrix (path / CDD basis / limits / EDD / conversion deadline): Branch or Digital KYC (OVD+PAN, no limit); V-CIP (equivalent to face-to-face); Aadhaar OTP e-KYC NF2F (₹1 lakh / ₹2 lakh / 1 year); NF2F other (EDD, high risk, first credit from own KYC-complied account).

## 13. ONB: Video-KYC (V-CIP) Procedure

**Rules to encode** [KYC-25 ¶26-27]
- **Uses**: CDD of new individual customers, proprietor, authorised signatories and BOs of legal entities (proprietorship also needs e-documents of activity proof); conversion of OTP e-KYC accounts; updation/periodic updation for eligible customers [¶26].
- **Infrastructure**: baseline cyber-security framework compliance; technology housed in the bank's premises and connection from the bank's own secured network domain; with cloud, data ownership with the bank and everything (including video) moved to bank's exclusively owned/leased servers immediately after the session, vendor retains no data; **end-to-end encryption**; consent recorded in auditable, alteration-proof manner; prevention of connections from **IP addresses outside India** or spoofed IPs; live **GPS geo-tagging** and date-time stamp on recordings; liveness/spoof detection plus face matching; AI use permitted; update workflows from detected/attempted/near-miss forged-identity cases and **report forged identity as a cyber event**; **VAPT and security audit by CERT-In empanelled auditors**, critical gaps closed before go-live, periodic repeat; functional/performance testing of app and APIs [¶27(1)].
- **Procedure**: written workflow/SOP; **specially trained** bank officials; liveness shall not exclude persons with special needs (no blinking/smiling required); disruption such as pausing/reconnecting must not create multiple video files; **call drop/disconnection = fresh session**; **vary the sequence/type of questions** to show the interaction is real-time; **reject if any prompting is observed**; factor in whether the customer is existing/new, previously rejected, or on a negative list; official records audio-video and photograph and gets identification information using **one of**: OTP-based Aadhaar e-KYC, offline Aadhaar verification, CKYCR download via KYC identifier, equivalent e-document of OVD (incl. DigiLocker); redact Aadhaar; **XML/Secure QR not older than three working days from the V-CIP date**; if the process cannot complete in one go, V-CIP must happen **within three working days** of obtaining the information (no incremental risk); if address differs from the OVD, capture current-address records; confirm economic and financial profile; capture a clear image of PAN (not needed if e-PAN); **verify PAN from issuing authority incl. via DigiLocker**; **printed copy of an e-document including e-PAN is not valid**; match photo and details of Aadhaar/OVD and PAN with the person; **assisted V-CIP** through BCs only at the customer end, with BC details kept; **accounts operational only after concurrent audit** [¶27(2)].
- **Records**: all data and recordings stored in systems **located in India**, time-stamped and searchable; official's credentials and activity log preserved; general record rules apply [¶27(3)].

**Citations**: [KYC-25] ¶26-27; [KYC-FAQ] Q19-21; [AMD-JAN20]; [AMD-0825 ¶4(v)]; [PPI-MD] ¶9.2 (V-CIP can open and upgrade full-KYC PPIs).

**Changed over time**
| Date | Change | Source |
|---|---|---|
| 9 Jan 2020 | V-CIP introduced; Aadhaar XML/QR "not older than **3 days**"; PAN verification "from the database of the issuing authority" | AMD-JAN20 (verified) |
| 28 Apr 2023 / 17 Oct 2023 | Amended paragraphs now read "**three working days**", added DigiLocker for PAN verification, cloud ownership, "ensuring no incremental risk", the extended three-working-day video window | KYC-16 fns 62-69 (which footnote carries which change was not individually mapped, UNVERIFIED) |
| 14 Aug 2025 | Liveness check shall not exclude persons with special needs | AMD-0825 ¶4(v) |
| 28 Nov 2025 | Renumbered ¶18 → ¶26-27; PA/PPI cross-references updated ("Paragraph 18 of MD on KYC" → "Paragraph 27") | REPEAL-PPI annexure |

**Edge cases**
1. *NRI tries V-CIP from abroad* → infrastructure must prevent connections from IP addresses outside India [¶27(1)(iii)]; V-CIP is therefore not available to a customer physically abroad (an inference from the rule; the rule does not mention NRIs expressly).
2. *Video call drops mid-session* → start a **fresh session** [¶27(2)(ii)].
3. *Customer downloads Aadhaar XML on Monday, V-CIP on Friday* → older than three working days if more than three working days have passed, so fresh XML/QR is needed [¶27(2)(viii)].
4. *Customer shows a printout of e-PAN* → invalid; need e-PAN in electronic form or a physical PAN card image [¶27(2)(xii)].
5. *Official hears someone coaching the customer* → reject the process [¶27(2)(iv)].
6. *Customer's name on a negative list* → factored in at an appropriate stage of the workflow [¶27(2)(v)] and sanctions rule ¶17(9).
7. *Account passes V-CIP but concurrent audit not done* → must stay non-operational [¶27(2)(xv)].
8. *Vendor keeps copy of the video* → cloud/vendor must retain no data [¶27(1)(i)].
9. *Customer with a facial difference cannot blink* → blinking not mandatory; special needs to be accommodated [¶27(1)(v) Expl.].

**Tables**: V-CIP controls checklist (infrastructure 9 items; procedure 16 items; records 2 items), CERT-In audit gating, three-working-day rule.

## 14. ONB: Min-KYC → Full-KYC Upgrade SOP

"Min-KYC" is not a defined term in the KYC Directions. In RBI usage the relevant products are (i) the **Small Account** [¶28], (ii) the **Aadhaar OTP-based e-KYC account** [¶25], (iii) **Small/minimum-detail PPIs** [PPI-MD ¶9.1], all upgraded to "full KYC" via ¶23 or V-CIP. Note for the corpus: use "small account" / "OTP e-KYC account" as the regulatory names and "Min-KYC" only as the bank's brand label.

**Rules to encode**
1. **Small Account** [¶28; RULES r.2(1)(fc), r.9(5)]: for a person without OVD; limits: **credits ≤ ₹1 lakh per financial year; withdrawals+transfers ≤ ₹10,000 per month; balance ≤ ₹50,000 at any time** (balance limit does not apply to Government grants, welfare benefits and procurement payments); self-attested photograph; designated officer certifies signature/thumb impression in his presence; open only at CBS-linked branches (or where foreign remittance credits can be manually blocked); **limits checked before each transaction**; operational for **12 months, extendable by 12 months if the holder furnishes evidence of having applied for an OVD within the first 12 months**; entire relaxation reviewed after 24 months; **no foreign remittance credit until identity fully established**; identity must be established under ¶23 or V-CIP on money-laundering suspicion; if an account stops qualifying because of credits/balance, withdrawals within small-account limits are still allowed; prisoners: signature before jail officer-in-charge and annual proof of address from him.
2. **OTP e-KYC account**: see section 12 item 2; convert via ¶23 identification or V-CIP, **with fresh Aadhaar OTP authentication if Aadhaar is used in V-CIP** [¶25(6)].
3. **Small PPI (bank-issued wallet)** [PPI-MD ¶9.1(i)]: minimum details = OTP-verified mobile number and self-declaration of a mandatory document/OVD number; monthly load ≤ ₹10,000, annual load ≤ ₹1,20,000, outstanding ≤ ₹10,000, monthly debit ≤ ₹10,000; purchases only (no cash withdrawal or funds transfer); **convert to full-KYC PPI within 24 months of issue, failing which no further credit** (the balance can still be used); cannot be reissued to the same user with the same mobile and minimum details. **Full-KYC PPI**: outstanding ≤ ₹2,00,000; funds transfer ≤ ₹10,000 a month, or up to ₹2,00,000 a month per pre-registered beneficiary; V-CIP can open or upgrade [PPI-MD ¶9.2].
4. **Upgrade mechanics**: any of ¶23(1)-(4) (Aadhaar e-KYC, offline Aadhaar, OVD/e-document, KYC Identifier) plus PAN/Form 60; or V-CIP; or Digital KYC; update CKYCR when account type changes (e.g. minor to normal) [CKYC-FAQ e8]; CKYC identifier prefixes: **S** small, **L** simplified, **O** OTP-based [CKYC-FAQ e6].

**Citations**: [KYC-25] ¶23, 25-28; [RULES] r.2(1)(fc), r.9(5); [PPI-MD] ¶9.1-9.2; [CKYC-FAQ].

**Changed over time**
- Small-account prisoner proviso inserted via G.S.R. 1038(E), PML Third Amendment Rules, 21 Aug 2017; foreign-remittance/identity-establishment conditions inserted via G.S.R. 381(E), 28 May 2019 (footnotes 74-75 of KYC-16); the temporary operation window **1 Apr to 30 Jun 2020** and "such other periods as the Central Government may notify" inserted by RBI circular DOR.AML.BC.No.66/14.01.001/2019-20 of 20 Apr 2020 [KYC-16 fn 76; KYC-25 ¶28(4)(vii)].
- NBFC simplified accounts (₹50,000 balance / ₹1 lakh credits, 12 months, alert at ₹40,000/₹80,000) existed in the 2016 text (¶24) and are not in the bank Directions; do not mix into a bank SOP [KYC-16].
- The OTP e-KYC "within a year" rule dates from the 2020 revision (UNVERIFIED which paragraph numbering at that time).
- PPI: "Rs.10,000" small-PPI structure with 24-month conversion in force since the 2021 MD; Full-KYC outstanding ceiling was raised from ₹1 lakh to ₹2 lakh by RBI circular of 19 May 2021 (search summary, UNVERIFIED). A 2026 draft MD proposing changes exists (UNVERIFIED, not final).

**Edge cases**
1. *Small account balance hits ₹50,000 after a ₹60,000 government grant* → balance limit does not apply to Government grants, welfare benefits and procurement payments [¶28(3) proviso]; ordinary credits breaching ₹1 lakh/year are blocked.
2. *Month 12, customer has applied for passport but not yet received it* → extension for 12 more months if evidence of **having applied** for an OVD within the first 12 months is furnished [¶28(4)(v)]; at month 24 the relaxation is reviewed, so a final KYC deadline must be set by the SOP.
3. *Foreign remittance (e.g. a family transfer) arrives for a small-account holder* → must not be credited until identity fully established under ¶23/V-CIP [¶28(4)(ix)].
4. *Customer exceeds ₹10,000 in withdrawals in a month by two transfers on the last day* → each transaction is checked **before** execution so the second fails [¶28(4)(iv)].
5. *OTP e-KYC account day 365* → conversion must be completed by full CDD or V-CIP; if V-CIP uses Aadhaar, fresh OTP authentication is required, not the old e-KYC [¶25(6)].
6. *Customer exceeds limit by receiving credits above ₹1 lakh* → account stops being a small account; withdrawals within small-account limits are still allowed [¶28 final proviso].
7. *Small PPI at 24 months, balance ₹4,000* → no further credits, customer can spend balance; closure proceeds go back to source or to a bank account after KYC [PPI-MD ¶9.1(i)].
8. *Small account holder under suspicion* → identity must be established fully (¶23 or V-CIP) [¶28(4)(viii)].
9. *CKYC record upload* → small accounts carry only personal details and certified photograph; OTP accounts carry the e-KYC PDF plus photo; prefix S/O visible to other REs [CKYC-FAQ e6].

**Tables**

| Product | Credits/yr | Balance cap | Monthly out | Tenure | Upgrade path | Source |
|---|---|---|---|---|---|---|
| Small account | ≤ ₹1,00,000 | ≤ ₹50,000 | ≤ ₹10,000 (withdrawals+transfers) | 12 m + 12 m with proof of OVD application; review at 24 m | ¶23 or V-CIP | KYC-25 ¶28 |
| OTP e-KYC account (deposit) | ≤ ₹2,00,000 | aggregate ≤ ₹1,00,000 | – | 1 year | ¶23 or V-CIP | KYC-25 ¶25 |
| OTP e-KYC term loans | ≤ ₹60,000/year | – | – | 1 year | same | KYC-25 ¶25(5) |
| Small PPI | load ≤ ₹1,20,000 | ≤ ₹10,000 | debit ≤ ₹10,000 | 24 m | full-KYC PPI | PPI-MD ¶9.1 |
| Full-KYC PPI | – | ≤ ₹2,00,000 | transfer ≤ ₹10,000 (₹2,00,000 pre-registered) | – | – | PPI-MD ¶9.2 |

## 15. ONB: Periodic Re-KYC SOP

**Rules to encode** [KYC-25 ¶42-43]
1. **Frequency from account opening or last KYC updation**: high risk **every 2 years**, medium **every 8 years**, low **every 10 years**; policy Board-approved. Exceptional measures (recent photo, physical presence, home-branch-only, shorter cycle) must be in the Board-approved policy [¶42(1), (5)(v)].
2. **Low-risk individuals** may keep transacting and must update **within one year of the due date or up to 30 Jun 2026, whichever is later**, with regular monitoring; includes dues that had already lapsed [¶42(2)].
3. **Individuals**: *no change* → self-declaration through registered email/mobile, ATM, online/mobile banking, letter; *change of address only* → self-declaration plus **positive confirmation within two months** (address verification letter, contact point verification, deliverables); optional OVD/deemed OVD copy for address if the Board-approved policy says so; **BC** may collect declarations after biometric e-KYC; BC gives acknowledgement; bank remains responsible; **Aadhaar OTP e-KYC (non-face-to-face)** and **V-CIP** can be used; ¶25 limits do not apply to updation; where current address differs from Aadhaar, declaration needs no positive confirmation but the Aadhaar-authentication mobile must match the profile mobile [¶42(3)].
4. **Minors turned major**: obtain **fresh photographs** and ensure CDD documents per current standards; may redo KYC [¶42(3)(v)].
5. **Legal entities**: no change → self-declaration (registered email, channels, letter from authorised official, board resolution) and confirm BO information is accurate and updated; change → process equivalent to onboarding a new LE [¶42(4)].
6. **Additional measures**: documents per current CDD standards even if no change (otherwise treat as fresh KYC; also when documents have expired); verify PAN with issuing authority; **acknowledgement with date of receipt**; prompt update of records and **intimation of date of updation**; facility at any branch (policy choice); migrate to current CDD standard; retrieve and apply CKYCR updates [¶42(5)(i)-(iv), ¶65(8)-(9)].
7. **Customer duty**: submit updated documents **within 30 days** of any change [¶42(6)]; [RULES r.9(9B)].
8. **Notices**: **at least three advance intimations (one by letter)** before due date and **at least three reminders (one by letter)** after; content: simple instructions, escalation help, consequences; log per customer; implement not later than **1 Jan 2026** [¶42(7)].
9. **Consequence of non-compliance**: PML Rules let the bank obtain identity records, failing which the bank **closes the account after due notice** [RULES r.10(3); KYC-FAQ Q28]; for PAN/Form 60, temporary cessation with notice and hearing, relaxation for infirm customers, closure on written refusal [¶43]. Inoperative accounts (no customer-induced transaction for over two years) reactivated by KYC update incl. V-CIP [KYC-FAQ Q36-37; circular dated 1 Jan 2024 cited there].
10. Do not reject updation without application of mind; decisions not automated [¶18; KYC-FAQ Q34].

**Citations**: [KYC-25] ¶18, 42, 43, 65; [RULES] r.9(9B), 9(12)(iii), 10(3); [KYC-FAQ] Q22-28, Q32, Q36-37.

**Changed over time**
| Date | Change | Source |
|---|---|---|
| 28 Apr 2023 | Updation framework revised (self-declaration modes; text amended at footnotes 112, 119) | KYC-16 fns |
| 17 Oct 2023 | Further amendments (footnotes 114, 127) | KYC-16 fns |
| 6 Nov 2024 | Acknowledgement and intimation of updation date; updation at any branch; risk-based exceptional measures documented in policy | KYC-16 fns 115, 118, 120-122 |
| 12 Jun 2025 | **Low-risk relaxation** (one year or 30 Jun 2026); **BC-assisted updation**; **due notices (3+3)** with implementation by 1 Jan 2026 | AMD-0625 |
| 28 Nov 2025 | ¶38 → ¶42; text unchanged "as is" | KYC-25 |
| 30 Jun 2026 | Date in the low-risk relaxation passes; after that, only the "within one year of falling due" limb can help a bank | KYC-25 ¶42(2) |

**Edge cases**
1. *Low-risk customer whose KYC fell due 1 Mar 2025* → "one year of due date" = 1 Mar 2026; "30 Jun 2026" is later, so the deadline is 30 Jun 2026.
2. *Low-risk customer whose KYC falls due 1 Mar 2026* → one year later = 1 Mar 2027, later than 30 Jun 2026, so the deadline is 1 Mar 2027 (today it is 5 Dec 2026, so this customer is within the window).
3. *Customer moves house only* → self-declaration + positive confirmation within two months; no new OVD needed unless the bank's policy asks [¶42(3)(ii)-(iii)].
4. *Updation via Aadhaar OTP from a different mobile than on file* → bank must ensure the Aadhaar-authentication mobile matches the profile mobile to prevent fraud [¶42(3)(vii)].
5. *Minor account holder turns 18* → fresh photograph, CDD to current standards, optionally fresh KYC [¶42(3)(v)]; MINORS also requires fresh operating instructions and specimen signature (section 20).
6. *Customer ignores three notices and three reminders* → bank may close the account after due notice under the PML Rules; cannot restrict mechanically without notice (design note: align with ¶43 notice-and-hearing language for PAN).
7. *CKYCR pushes an update* → bank must retrieve and update its record [¶65(8)].
8. *Document validity expired during updation* → onboarding-equivalent KYC [¶42(5)(i)].
9. *SMS with a link "to update KYC"* → RBI cautions customers; the bank's communications must not look like phishing (RBI press release of 13 Sep 2021 per KYC-FAQ Q29).

**Tables**: periodicity (2/8/10 years), update modes by customer type, notice sequence (3 before due + 3 after, ≥ 1 letter each), address confirmation (2 months), customer duty (30 days).

## 16. ONB: CKYC Upload/Download SOP

**Rules to encode**
1. **Registry**: CERSAI authorised as the Central KYC Records Registry by Gazette S.O. 3183(E), 26 Nov 2015 [KYC-25 ¶65(1)]. A **KYC Identifier** is issued after de-duplication; the bank communicates it to the customer [RULES r.9(1B); KYC-25 ¶65(7)]. The CKYC number is **14 digits** [CKYC user manual, via search summary; the manual text I extracted confirms "14 digit valid CKYC number"].
2. **Upload** within **10 days** of commencement of an account-based relationship [RULES r.9(1A); KYC-25 ¶65(2)]; individual accounts opened on or after **1 Jan 2017** (SCBs) and legal entities on or after **1 Apr 2021** (templates by CERSAI) [¶65(5)-(6)]; earlier accounts uploaded at periodic updation or when updated information is obtained [¶65(8)].
3. **Update** within **7 days** of obtaining additional/updated information; CKYCR informs all REs that dealt with the customer; each RE retrieves and updates its record [¶65(8); r.9(1D), (1H)].
4. **Download**: obtain KYC Identifier from customer or retrieve it; get KYC records online; **no fresh documents** unless the record has changed, is incomplete or non-compliant, document validity lapsed, or the bank needs more for identity/address/EDD/risk [¶65(10); r.9(1C)]. **Explicit customer consent** needed [KYC-FAQ Q16].
5. **Responsibility**: RE that last uploaded/updated the record is responsible for verifying identity/address; a bank **downloading and relying** on a current, compliant record need not re-verify identity/address, but stays responsible for all other CDD aspects [¶65(10) Explanation, inserted 29 Dec 2025; r.9(1E)]. KYC records cannot be used for other purposes or passed to third parties without authority [r.9(1F)].
6. **Operational details** [CKYC-FAQ]: documents scanned grey-scale 150-200 DPI; photograph passport-style, 200x230 pixels, under 50 kb; max 350 kb per individual KYC record; formats tif/tiff/pdf/jpeg/jpg; bulk upload via SFTP with digitally signed master zip; DSC required for users; **account types: Normal, Simplified (prefix L), Small (prefix S), OTP-based (prefix O)**; update request needed on change of details, doubt about veracity, or change of account type (e.g. minor to normal); residential status values: Resident, NRI, Foreign National, PIO; foreign nationals' address proof via foreign government documents or letters of foreign embassies in India (only where identity proof is passport, driving licence or voter ID).
7. **OTP e-KYC accounts**: indicate "OTP-based" on upload; other REs shall not open accounts relying on such records [¶25(8)].

**Citations**: [RULES] r.9(1A)-(1H), 10(1); [KYC-25] ¶65, 25(8); [AMD-1225]; [CKYC-FAQ]; [KYC-FAQ] Q14-18.

**Changed over time**
- **29 Dec 2025** (v1 → v2 trap): before this date the Directions did not state who bears verification responsibility for a CKYCR download; the Explanation now places it on the last uploader/updater and relieves the downloader, citing Department of Revenue OM of 18 Sep 2025 "CKYCR and the ultimate responsibility of REs" [AMD-1225]. The Rules text (r.9(1E)) already said the last verifier is responsible for verifying authenticity.
- Rule 9(1A) "ten days" is bracketed in the consolidated Rules (an amended figure); the earlier figure ("three days" is what I recall) is **UNVERIFIED**.
- LE upload began for accounts from 1 Apr 2021; individual upload from 1 Jan 2017 (SCBs) / 1 Apr 2017 (other REs); "live run" started 15 Jul 2016 [¶65(5)-(6)].
- Dec 2020 (DOR.AML.BC.No.31/14.01.001/2020-21) and Nov 2024 amendments touched the CKYCR paragraph [KYC-16 fns 147-149].

**Edge cases**
1. *Customer gives KYC Identifier but the downloaded address proof is expired* → request fresh document [¶65(10)(iii)].
2. *Downloaded record flagged "O" (OTP e-KYC)* → cannot be used to open an account elsewhere [¶25(8)].
3. *Bank uploads on day 11* → breach of the 10-day rule; each day of delay is a violation only for FIU reporting (r.8(4)), but the CKYC rule is stated as a duty on the reporting entity (design note: treat as a reportable control failure).
4. *Customer updates address at another RE* → CKYCR notifies; the bank must retrieve and update, and does not need to re-verify if the record is current and compliant [¶65(8), Expl.].
5. *Minor account converts to normal at 18* → CKYC update request for change of account type [CKYC-FAQ e8].
6. *Foreign national customer* → residential-status "Foreign National" and the special address-proof rule [CKYC-FAQ l1-l2].
7. *Customer refuses consent for download* → must collect documents afresh; consent is explicit [KYC-FAQ Q16].
8. *Record obtained but the bank wants a risk profile or EDD* → may ask for more documents under ¶65(10)(iv).

**Tables**: CKYC timelines (10 days upload; 7 days update; consent mandatory; 14-digit identifier; prefixes S/L/O), responsibility matrix before/after 29 Dec 2025.

## 17. ONB: OVD Verification Checklist

**Rules to encode**
1. **OVD list** [¶5(1)(xiv)]: passport; driving licence; proof of possession of Aadhaar number (in a form UIDAI issues); Voter's Identity Card issued by the Election Commission of India; NREGA job card **duly signed by an officer of the State Government**; letter issued by the National Population Register containing name and address. (**PAN is not an OVD**; PAN/e-PAN/Form 60 is a separate, mandatory requirement [¶23(5)].)
2. **Deemed OVDs for proof of address only**, where the OVD lacks an updated address: utility bill **not more than two months old** (electricity, telephone, post-paid mobile, piped gas, water); property or municipal tax receipt; pension/family-pension payment orders issued by government departments/PSUs if they contain the address; letter of allotment of accommodation from employer (State/Central Government, statutory/regulatory bodies, PSUs, scheduled commercial banks, financial institutions, listed companies) and leave-and-licence agreements with such employers. **Current-address OVD to be submitted within three months** [¶5(1)(xiv)(b)-(c); RULES r.9(18)].
3. **Foreign nationals**: if the OVD has no address, accept documents issued by foreign government departments or a letter from the foreign Embassy/Mission in India [¶5(1)(xiv)(d)].
4. **Name change**: an OVD is valid despite a name change **if supported by a marriage certificate issued by the State Government or a Gazette notification** [¶5(1)(xiv) Expl.; KYC-FAQ Q9].
5. **Equivalent e-document**: issuing authority's valid digital signature (including DigiLocker issuance); bank verifies the digital signature under the IT Act and takes a **live photo** [¶5(1)(x), ¶23 proviso (iii)]. Printed e-documents are not valid in V-CIP [¶27(2)(xii)].
6. **Certified copy**: comparison of the copy with the original by an authorised officer, recorded on the copy. For NRI/PIO/FPI: copy certified by authorised officials of overseas branches of Indian scheduled banks, branches of overseas banks with which Indian banks have relationships, **Notary Public abroad, Court Magistrate, Judge, Indian Embassy/Consulate General** [¶5(1)(v); AMD-0926].
7. Aadhaar: offline verification where possible, else digital KYC; redact number; authentication via UIDAI only when submitted under ¶23(1); Aadhaar number is voluntary [¶23].
8. Joint account: all holders submit [KYC-FAQ Q12]. Thumb impression accepted for illiterate customers in face-to-face mode [FAQ Q35].
9. Proprietorship: two of eight business-activity proofs, or one with contact point verification [¶31-32].

**Citations**: [KYC-25] ¶5(1)(v),(x),(xiv), 23-24, 27, 31-32; [RULES] r.2, 9(18)-(19); [KYC-FAQ] Q5-Q9, Q12, Q35; [FIU-FAQ] (stale OVD text, see below).

**Changed over time**
- The FIU-IND FAQ page lists a **different, older OVD set** (including PAN card and "simplified measures" documents such as bank/post-office statements, gazetted officer's letter). It is stale relative to RBI's current list; treat any corpus passage that lists PAN as an OVD as a deliberate v1 trap. The date PAN left the RBI list was not confirmed (UNVERIFIED).
- 20 Apr 2018: relative's OVD as address proof, "simplified procedure" and six-month deferral deleted [KYC-16 fns 70-72].
- Deemed-OVD illustration (Chennai/New Delhi) added to the Directions text in 2025 [KYC-25 ¶5(1)(xiv)]; the FAQ Q8 carried it earlier.
- 18 Sep 2026: certified-copy certifier list extended to FPIs (no change to the list of certifiers) [AMD-0926].

**Edge cases**
1. *Aadhaar letter (OVD) has a Delhi address; customer lives in Chennai* → customer may file a **self-declaration of current address** where the bank authenticates via UIDAI [¶23 proviso (i)]; otherwise use deemed OVD and obtain current-address OVD within three months.
2. *Electricity bill is 61 or 62 days old* → limit is "not more than two months old"; the SOP must define date arithmetic (design note).
3. *Prepaid mobile bill* → only **post-paid** mobile bills are listed [¶5(1)(xiv)(b)].
4. *Married customer's passport shows maiden name* → accept with a marriage certificate issued by the State Government or a Gazette notification [FAQ Q9].
5. *NREGA job card not signed by a State Government officer* → not an OVD [¶5(1)(xiv)].
6. *Foreign passport without address, customer living in India* → foreign-government document or letter from the foreign Embassy/Mission in India [¶5(1)(xiv)(d)].
7. *Self-attested vs certified* → "certified copy" requires officer comparison with the original; self-attestation alone is not "certified" (except small account photograph) [¶5(1)(v), ¶28(4)(i)].
8. *Customer submits e-Aadhaar with QR* → details may be auto-populated from QR in Digital KYC [¶24(8)].

**Tables**: OVD vs deemed-OVD matrix; certifier list for NRI/PIO/FPI; document validity rules (two months, three months, 30 days to report change).

## 18. ONB: NRI Onboarding SOP

**Rules to encode**
1. **Definitions** [FEMA-5R ¶2]: **NRI** = person resident outside India who is a citizen of India; **PIO** = person resident outside India, citizen of another country (not Bangladesh/Pakistan/other specified), meeting one of four lineage conditions; includes an **Overseas Citizen of India** cardholder.
2. **Accounts** [FEMA-5R ¶5; NRI-FAQ Q3]: **NRE** (rupee, NRIs/PIOs; savings, current, recurring, fixed; repatriable; fixed deposits 1 to 3 years, banks may accept longer); **FCNR(B)** (foreign currency, term deposits only, 1 to 5 years, NRIs/PIOs); **NRO** (rupee, any person resident outside India for bona fide rupee transactions; as applicable to resident accounts for deposit periods; **not repatriable except current income; balances remittable up to USD 1 million per financial year (April-March)** with other eligible assets, including transfer to NRE within the facility) [REMIT ¶3.2; NRI-FAQ]. Pakistan/Bangladesh persons need RBI prior approval; Bangladeshi individuals may open NRO with valid visa and FRO/FRRO residence permit; minority-community citizens of Bangladesh/Pakistan with LTV can open one NRO account [NRI-FAQ Q4].
3. **Joint holding**: NRE/NRO per the FAQ table (NRE: with other NRIs/PIOs, or with a resident relative on "former or survivor" basis, resident relative may operate as POA holder during the NRI/PIO's lifetime; NRO: with residents on "former or survivor" basis too). The reverse case: a **resident** may add an NRI close relative as joint holder "either or survivor" in a resident account, with restrictions; if the NRI becomes the survivor, the account becomes an **NRO** account [MISC-FED ¶3].
4. **POA in favour of a resident**: NRE: only local payments or remittance to the account holder; NRO: local rupee payments, current income to the holder abroad, remittance to the holder, with repatriability limits [NRI-FAQ Q3].
5. **KYC** [KYC-25]: same CDD, with **certified copies** possible from overseas certifiers (¶5(1)(v), as amended 18 Sep 2026); non-face-to-face NRI onboarding is covered by **EDD ¶44** (copy of OVD certified by additional authorities counts as non-face-to-face; high-risk until face-to-face/V-CIP; first transaction a credit from an existing KYC-compliant account; positive address confirmation; PAN verified; mobile number locked); **V-CIP is not available to customers connecting from outside India** (IP block); **FATCA/CRS** self-certification and Form 61B/NIL reporting [¶66]; PEP rules for foreign PEPs [¶45]; FATF jurisdiction EDD [¶61]; correspondent/wire rules for inward remittances [¶74].
6. **Foreign students (NRO)** [¶48]: passport with visa/immigration endorsement and admission letter; **local address declaration within 30 days**, verified; pending verification, foreign remittances ≤ **USD 1,000** and withdrawals ≤ **₹50,000** during the 30 days; Pakistani nationals need prior RBI approval; treated as normal NRO afterwards.
7. **Tourists / short-stay foreigners**: NRO account may be opened with funds remitted from outside or by sale of foreign exchange; balance repayable at departure if the account is ≤ six months old and has no local credits except interest [NRI-FAQ Q5].
8. **Return to India** [NRI-FAQ Q3 "Change in residential status"]: NRE accounts must be designated as resident accounts or funds moved to **RFC** accounts at the holder's option **immediately** upon return for employment or change in residential status; **FCNR(B)** deposits may continue to maturity at contracted rate and on maturity are converted into resident rupee deposit or RFC; **NRO** accounts **may** be designated resident on return "for any purpose indicating his intention to stay in India for an uncertain period"; when a resident becomes non-resident, existing resident accounts are designated NRO. Foreign assets held while non-resident can be retained and used freely by the returned person within FEMA limits [MISC-FED ¶2].

**Citations**: [FEMA-5R] ¶2, 5, 9; [NRI-FAQ]; [REMIT] ¶3.2; [MISC-FED]; [KYC-25] ¶5(1)(v), 44, 45, 48, 61, 66; [AMD-0926]. The Schedules 1 and 3 to FEMA 5(R) sit on a captcha-protected RBI page; I relied on RBI's FAQ table (schedule paragraph numbers UNVERIFIED).

**Changed over time**
- **18 Sep 2026**: certified-copy alternative previously limited to NRIs/PIOs extended to **FPIs** [AMD-0926]. For NRI SOP v1 (before this date) the certifier list applied only to NRI/PIO.
- FEMA 5(R) amended on 18 Jun 2026 (Notification FEMA 5(R)(6)/2026-RB): SNRR eligibility widened from "any person resident outside India having a business interest in India" to "any person resident outside India" (and an IFSC definition inserted) [FEMA-5R fns]; earlier amendments 15 Jan 2025 (nomination, SNRR), 6 May 2024, 16 Jul 2019, 9 Nov 2018.
- USD 1 million remittance ceiling per financial year for NRO balances is unchanged in the 2026 Master Direction text I read [REMIT ¶3.2].
- NRO-to-resident "may" vs NRE-to-resident "should": a bank's own web pages sometimes say both are mandatory; RBI's table is the source.

**Edge cases**
1. *NRI returns to India permanently* → NRE must be re-designated resident (or moved to RFC) immediately; NRO may be re-designated; FCNR(B) continues to maturity [NRI-FAQ Q3].
2. *NRI remits USD 1.4 million from NRO in a financial year* → ceiling is USD 1 million per financial year; documents and the undertaking (money not borrowed/transferred from another NRO account) required [REMIT ¶3.2].
3. *NRI tries V-CIP while abroad* → IP-block prevents it; use certified-copy route with EDD ¶44 or branch/BC [¶27(1)(iii), ¶44].
4. *Resident mother and NRI son joint "former or survivor"* → allowed; if on the mother's death the NRI becomes the survivor of a resident account, the account must be re-categorised as NRO [MISC-FED ¶3].
5. *Foreign student, 31 days, local address not yet declared* → the 30-day window has lapsed; SOP must restrict operations (design note); during the window ≤ USD 1,000 inward and ≤ ₹50,000 withdrawal [¶48].
6. *Bangladeshi national with FRRO residence permit* → NRO allowed with visa and permit; Pakistani nationals/ownership need RBI prior approval [NRI-FAQ Q4].
7. *NRI customer from FATF-flagged jurisdiction* → EDD and written findings [¶61].
8. *OCI cardholder resident abroad* → counts as PIO and may open NRE/NRO/FCNR(B) [FEMA-5R ¶2(x) Expl.].

**Tables**: NRE / FCNR(B) / NRO comparison (currency, who, joint, credits, debits, repatriability, loans, POA, change in residential status).

## 19. ONB: Onboarding Rejection Handling

**Rules to encode**
1. **No account, no transaction** where CDD cannot be applied owing to non-cooperation or unreliable documents; **consider an STR** [¶17(2)-(3)]. No anonymous/benami accounts [¶17(1)]; no account matching a sanctions list [¶17(9)].
2. **Do not reject without application of mind**; **the reasons must be recorded by the officer**; applies to onboarding and periodic updation; the Acceptance Policy must not exclude the financially/socially disadvantaged, including PwDs [¶18; AMD-0825]. **Rejection is not to be automated; decisions reviewed by an authorised official** [KYC-FAQ Q34].
3. **Suspicion plus tipping-off risk** → stop CDD and file STR [¶19].
4. **V-CIP specific rejections**: prompting at customer's end → reject; previously rejected case or negative list flagged at workflow stage; fresh session on call drop [¶27(2)(ii), (iv), (v)].
5. **Risk-category and reason confidentiality** - do not tell the customer the risk categorisation or its reasons [¶20(4)].
6. **Do not ask for introduction** [¶21(7)] and do not demand documents beyond policy without explicit customer consent for additional information [¶17(5)].
7. **Biometric/Aadhaar failure** is not a ground for denial for a s.7 beneficiary: exception route with database [¶23].
8. **Reporting**: STR for attempted account opening is reportable ("transaction" includes opening an account; suspicious transaction includes attempted) [¶5(1)(xviii),(xx)]; attempted transactions by a designated person under UAPA/WMD orders reported [UAPA-ORD ¶5.1(v); ¶57].

**Citations**: [KYC-25] ¶5, 17-21, 23, 27; [AMD-0825]; [KYC-FAQ] Q33-34; [PMLA] s.12(1)(b).

**Changed over time**
- **14 Aug 2025**: the "no rejection without application of mind; record reasons" sentence and reference to PwDs were added to the Customer Acceptance Policy paragraph (old ¶11; now ¶18) [AMD-0825 ¶4(ii)]. The June 2025 FAQ (written before it) answers Q34 on automated rejection; the 9 Jun 2025 FAQ is dated before the 14 Aug amendment, so the two should not be assumed in sync (UNVERIFIED how the FAQ's "reviewed by an official" rule relates to the later paragraph).
- 20 Apr 2018: six-month verification deferral for low-risk customers deleted [KYC-16 fn 71]. A v1 SOP that offers a six-month grace is obsolete.

**Edge cases**
1. *Customer won't give PAN or Form 60* → CDD not complete; do not open; consider STR; for existing customers see ¶43 temporary cessation/closure [¶17(2), ¶43].
2. *Application rejected by the fraud engine automatically* → reviewed by an authorised official, reasons recorded [FAQ Q34; ¶18].
3. *Name match on UN list* → do not open; report as per section 6 [¶17(9), ¶56].
4. *Elderly applicant cannot complete biometric e-KYC* → exception route, not rejection [¶23].
5. *Applicant previously rejected applies again via V-CIP* → V-CIP workflow must factor in the earlier rejection [¶27(2)(v)].
6. *Applicant discloses fraud intent when asked for source of funds* → file STR; do not tell the applicant (¶19).
7. *Applicant is a PwD whose liveness check fails* → liveness shall not exclude persons with special needs [¶27(2)(i); AMD-0825 ¶4(v)].
8. *Rejection reason shown to customer* → give a neutral reason; do not reveal risk-category or STR (¶20(4), ¶54).

**Tables**: rejection reason codes mapped to rules: R1 CDD incomplete (¶17(2)); R2 unreliable documents (¶17(2)); R3 sanctions match (¶17(9)); R4 V-CIP prompting (¶27(2)(iv)); R5 PAN verification failed (¶17(10)); R6 suspicion/tipping-off (¶19).

## 20. ONB: Minor Accounts SOP

**Rules to encode** [MINORS, 21 Apr 2025]
1. **Minors of any age** may open and operate **savings and term deposit** accounts through a **natural or legal guardian**; may also open with **mother as guardian** (per RBI circular DBOD.Leg.BC.158/C.90(H)-76 of 29 Dec 1976, which allows fixed and savings accounts with mother as guardian if the account is not overdrawn).
2. **Minors above an age set by the bank, not less than 10 years**, may open and operate savings/term deposit accounts **independently**, up to amounts and on terms fixed by the bank under its risk policy; terms conveyed to the account holder.
3. On **attaining majority**: obtain **fresh operating instructions and specimen signature**; if the guardian operated the account, **get the balance confirmed**; banks must take **advance action** (communicate to minors nearing majority).
4. Banks may offer internet banking, ATM/debit card, cheque book to minors per risk policy, product suitability and customer appropriateness. **Never overdrawn**: accounts always remain in credit.
5. **CDD** at opening and **ongoing due diligence** per the KYC Directions [MINORS ¶2]. On majority: **fresh photograph** and CDD documents per current standards, with fresh KYC where required [KYC-25 ¶42(3)(v)]. CKYC: update the record when account type changes from minor to normal [CKYC-FAQ e8].
6. **Policies aligned by 1 Jul 2025**; ten earlier circulars repealed (list: RPCD 8 Jan 1985; UBD 22 Feb 1985; DBOD 8 Sep 1989 and 6 Oct 1989; UBD 2 Jan 1990; DBOD.No.Leg.BC.108/09.07.005/2013-14 of 6 May 2014; UBD 12 May 2014; RPCD 12 May 2014, 27 May 2014 and 9 Sep 2014).

**Citations**: [MINORS]; [KYC-25] ¶42(3)(v), ¶17(6)-(7); [CKYC-FAQ] e8; [KYC-FAQ] Q4, Q12.

**Changed over time**
- 21 Apr 2025 consolidation repealed the ten circulars above (v1 SOP = pre-21-Apr-2025 per 2014 circular rules; v2 = this circular). The detailed content of the 6 May 2014 circular (earlier minimum age/amount limits) was not retrieved; the difference is **UNVERIFIED**, so do not assert "the age was previously X".
- The minors circular still points to "Master Direction on KYC, 2016"; from 28 Nov 2025 read it as the Commercial Banks KYC Directions 2025 (0.1).

**Edge cases**
1. *Minor turns 18 next week* → bank must have already communicated; fresh signature and instructions; balance confirmation if guardian operated; fresh photograph and current-standard CDD [MINORS ¶2; KYC-25 ¶42(3)(v)].
2. *Mother opens account for child while father is alive* → allowed per RBI circular of 1976, subject to the no-overdraft safeguard [MINORS embedded circular].
3. *12-year-old wants own debit card and UPI* → bank may fix independent-operation terms (age ≥ 10) and facilities per policy [MINORS ¶2]; guardian-operated otherwise.
4. *Auto-debit mandate would overdraw a minor's account* → not permitted; account must remain in credit [MINORS ¶2].
5. *Guardian dies* → no RBI rule found in the circular for replacement guardian; follow legal guardian/court order; **age of majority (18, or 21 where a court-appointed guardian exists) is under the Indian Majority Act, 1875: UNVERIFIED**, not fetched.
6. *Minor term deposit matures after the minor turns 18* → fresh instructions and signature needed at majority; bank must "take advance action" [MINORS ¶2].
7. *CKYC record for the minor* → the template for minors/guardian was not found (UNVERIFIED); the CKYC FAQ confirms update on conversion from minor to normal.
8. *Joint-account request with guardian as co-holder* → CDD applies to all joint holders [¶17(7)]; practice of guardian plus minor is a bank choice (design note).
9. *Small account for a minor with no OVD* → possible only if the product conditions in ¶28 are met; the minors circular is silent (UNVERIFIED how the two interact).

**Tables**: minor account matrix (age band / who operates / allowed products / facilities / limits): any age / guardian / savings and term deposits / per bank risk policy; ≥ bank-set age (floor 10) / minor independently within bank-set limits; majority / account holder with fresh KYC and signature.

---

## 21. Index of UNVERIFIED items (and why)

1. **Rule 9(1A) earlier CKYC upload period** ("three days"): only the bracketed "[ten days]" confirms a change; prior figure from memory.
2. **Date of the FIU-IND-hosted consolidated PML Rules**: the copy shows bracketed amendments but no "as of" date; confirm against the Gazette before citing a current rule number.
3. **Form 61B → Form 166 / Rule 239 Income-tax Rules 2026 / 31 May**: from a search summary only; CBDT pages returned 403 to my fetch.
4. **Pre-2013 ten-year retention**: RBI 2009 circular found only as a search snippet; s.12 substitution date (15-02-2013) is verified, the old period is not.
5. **Banking Companies (Period of Preservation of Records) Rules, 1985** schedule periods: not retrieved.
6. **Payment-data FAQ date** (a search summary said 26 Jun 2019) and **absence of any repeal** of the 2018 circular.
7. **Governance Directions Second Amendment effective 1 Jan 2027 and CCO changes**: search summary only.
8. **Governance Amendment Directions 2026 text** behind KYC-25 footnote 3 (¶11 substitution w.e.f. 1 Oct 2026).
9. **Old "Operation of Bank Accounts and Money Mules" paragraph** (replaced 27 Nov 2026): not retrieved; RBI 11 Sep 2026 press release and Supreme Court order of 4 Aug 2026: search summary only.
10. **STR "7 days of arriving at a conclusion" in an older NBFC circular**: secondary summary; the current seven-working-day wording is from FIU-IND's FAQ.
11. **Cash-report rule history** (when the monthly aggregation limb was added) and **how FIU treats splitting of cross-border wires or a 15th-day holiday**.
12. **Applicability of Rule 7 (vigil mechanism) to banking companies** and **SEBI LODR Reg. 22** text; **later revisions of the RBI Protected Disclosures Scheme**.
13. **FEMA 5(R) Schedules 1 and 3** (RBI Schedule PDFs are behind a captcha); I used the RBI FAQ comparison table. Schedule paragraph numbers not cited.
14. **PAN's historical status as an OVD** and removal date.
15. **Which 2023 amendment (28 Apr vs 17 Oct) changed which V-CIP/periodic-updation sentence**: footnote-level mapping not completed for every paragraph.
16. **PPI Full-KYC ₹2 lakh increase date (19 May 2021)** and the **2026 draft PPI MD**.
17. **Minors**: content of the 6 May 2014 circular; the CKYC minor template; interaction with small-account rules; **Indian Majority Act, 1875** age rule.
18. **Aadhaar Data Vault** (token + last four digits storage) is not in any source I read; PMLA s.11A(4) says Aadhaar number is not stored.
19. **DPDP Act interplay with KYC record retention and deletion**: not researched.
20. **IBA red-flag indicators** for alert design: not fetched.
21. **WMD order file number**: only the date (1 Sep 2023) and the Director FIU-India as CNO were confirmed.
22. **First introduction of ¶62 (name-screening technology)** and exact wording of 2016 periodic-updation text before 2023.

## 22. Notes for corpus authors

- Prefer the **Commercial Banks – KYC Directions, 2025** names and ¶ numbers in v2 documents; keep "Master Direction – KYC Direction, 2016" and old ¶ numbers in v1 documents so that retrieval has to disambiguate by effective date.
- Strong version pairs with verified dates: (a) low-risk re-KYC window (12 Jun 2025 rule, value "30 Jun 2026 or one year from due date"); (b) V-CIP XML/QR age "3 days" (9 Jan 2020) → "three working days" (current); (c) CKYCR reliance before and after 29 Dec 2025; (d) certified-copy certifiers NRI/PIO only → plus FPIs (18 Sep 2026); (e) compliance function circular 11 Sep 2020 → Directions 31 Jul 2026 (CCO age proviso, Senior Supervisory Manager); (f) debit-hold SOP (27 Nov 2026, commencing 1 Jul 2027); (g) KYC MD 2016 → Directions 2025 renumbering; (h) rejection "without application of mind" sentence (14 Aug 2025).
- Do not let the corpus say that Kosha stores or processes payment data outside India beyond what the FAQs allow.
