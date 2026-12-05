---
doc_code: LGL-POL-006
version: "1.1"
review_due: 2028-01-15
regulatory_refs:
  - "Digital Personal Data Protection Act, 2023, ss.5, 6, 7, 9"
  - "Digital Personal Data Protection Rules, 2025, rr.3, 4 and First Schedule, 6, 8, 10, 11"
  - "Reserve Bank of India (Digital Lending) Directions, 2025, para 12"
  - "Reserve Bank of India (Commercial Banks – Responsible Business Conduct) Directions, 2025, para 66 (SMS alerts)"
  - "Reserve Bank of India (Commercial Banks – Know Your Customer) Directions, 2025, para 50"
tags: [consent, dpdp, consent-manager, withdrawal, marketing, children, digital-lending]
revision_history:
  - { version: "1.1", date: 2026-01-15, summary: "Added the 90-day bar on asking again after revocation, the Consent Manager section (Rule 4, from 13 November 2026) and the records rule." }
  - { version: "1.0", date: 2025-06-02, summary: "First issue under the Digital Personal Data Protection Act, 2023." }
---

## 1 Purpose

This policy sets how Kosha asks for, records, honours and ends a Customer's consent to the use of personal data. It applies the Digital Personal Data Protection Act, 2023 (DPDP Act) and the DPDP Rules, 2025, and the consent rules of the Reserve Bank of India (RBI). The Privacy Notice (LGL-POL-002) tells the Customer what we do; this policy tells staff what they must do.

## 2 Scope

2.1 It covers every Kosha product, channel and campaign that processes personal data on the basis of consent, including marketing, optional app features, partner sharing, digital lending data and anything a Customer is asked to tick.

2.2 It does not cover processing that needs no consent: processing for a legal obligation (KYC, PMLA record keeping, CERT-In logs), under a court order, or for a medical emergency (DPDP Act s.7). The Customer cannot withdraw consent for those.

## 3 Policy statements

3.1 **One consent, one purpose.** Each purpose has its own request, written in plain words, with the data and the purpose named. Purposes are never joined, for example marketing and credit scoring.

3.2 **Default is No.** Every optional toggle and box is off until the Customer turns it on. A pre-ticked box is not consent.

3.3 **Service is not conditional.** An account, a card or a payment is never refused because the Customer declined a consent that is not needed for it. **Marketing consent is separate from service** and is never part of the account-opening terms.

3.4 **Free, specific and informed.** A request is shown with the Privacy Notice link, the means to withdraw and the route to complain to the Data Protection Board (Rule 3).

3.5 **Withdrawal is as easy as giving.** If consent was given in one tap, it can be withdrawn in one tap, in the same place in the app. We, and our processors, stop processing for that purpose within a reasonable time, which Kosha fixes at **3 working days**, unless a law requires or permits it to continue (s.6(6)).

3.6 **Burden of proof.** Kosha must be able to prove that notice was given and consent obtained (s.6(10)).

## 4 Consent Managers

4.1 A Customer may give, manage and withdraw consent through a registered **Consent Manager**. Registration under Rule 4 starts on **13 November 2026**; a Consent Manager must be an Indian company with net worth of at least ₹2 crore and must act in a fiduciary capacity with controls on conflicts of interest and no sub-contracting.

4.2 Kosha accepts a consent or a withdrawal received from a registered Consent Manager as if the Customer had made it in the app.

4.3 There is no bank-side substitute if a Consent Manager's gateway is down: Kosha keeps its own direct channels open and does not create consents on the Customer's behalf.

## 5 Withdrawal and the 90-day bar

5.1 After a Customer withdraws consent for a purpose, Kosha **does not ask for the same consent again for 90 days**. The 90 days start the day after the withdrawal; the first day a new request may be shown is the 91st.

5.2 The bar applies to every channel (app, SMS, email, WhatsApp, calls, staff at a branch partner). It does not stop the Customer from turning the consent on again themselves at any time.

5.3 The bar does not apply to messages that are not marketing: transaction alerts, security notices and notices of change in charges. SMS alerts of electronic banking transactions are mandatory regardless of marketing consent (RBC Directions para 66).

5.4 Withdrawal of consent for **one purpose** does not affect others. Marketing withdrawn: the account carries on.

## 6 Records

6.1 For every consent Kosha keeps an artefact: Customer, purpose, text shown, version of the notice, channel, timestamp (IST), and withdrawal time. Logs are kept for at least one year (Rules 6 and 8); KYC-related records follow the five-year rule in CMP-POL-006.

6.2 Records of withdrawal are never deleted while the 90-day bar is running.

## 7 Children

7.1 A child is under 18. Processing a child's data needs the **verifiable consent of a parent or guardian**, checked against reliable records or a government-issued identity or age token such as DigiLocker (Rule 10), from 13 May 2027. A guardian of a person with a disability follows Rule 11. Kosha never tracks, monitors or targets a child with advertising (s.9).

7.2 Where RBI rules let a minor aged 10 or above operate an account independently, Kosha still verifies the guardian's consent for the data processing (ONB-SOP-009).

## 8 Digital lending and cards

8.1 For loans distributed for the Partner Bank (LGL-GDL-008): data collection is need-based and needs prior explicit consent with an audit trail; no access to contacts, files, call logs or telephony; one-time access to camera, microphone or location only when needed. The borrower can give or deny consent, restrict disclosure, set retention, revoke consent and ask for deletion. The purpose is stated at each stage, and explicit consent is needed before sharing with a third party, except as the law requires.

8.2 For debit cards, no card is issued or upgraded that the Customer did not request.

## 9 Governance

The Data Protection Officer owns this policy and reports consent metrics (opt-in, withdrawal, bar breaches) quarterly to the Risk Management Committee. Marketing runs consent checks before every send (MKT-POL-002, MKT-SOP-005).

## 10 Worked examples and edge cases

**10.1 Asking again on day 60.** A Customer withdraws marketing consent on 10 February 2026. On 11 April 2026 (day 60) a campaign tries to show the consent prompt again. It is **blocked**. Ninety days run to 11 May 2026; the earliest day a request may be shown is **12 May 2026**. If the Customer turns the consent on themselves on 20 February, that is allowed and the bar ends.

**10.2 Consent bundled into opening.** An account-opening screen has a pre-ticked box "I agree to receive offers" inside the terms. This is invalid: it is not a default of No, it is not separate from service, and it is not specific. Treat the marketing consent as **not given**, stop marketing, and ask separately and unticked. No 90-day bar applies, as nobody withdrew.

**10.3 Withdrawal of a legal-obligation consent.** A Customer says "withdraw my consent for using my PAN". Kosha holds the PAN to comply with KYC rules, a legal obligation; consent is not the ground. Explain that processing stays, and tell them how long records are kept.

**10.4 Co-brand partner.** A Customer withdraws consent to share data with a co-brand partner but keeps the card. Kosha stops the sharing within 3 working days. Data needed to run the contract stays.

**10.5 A 15-year-old.** A parent consents for a 15-year-old's app features. From 13 May 2027 the verifiable-consent route (Rule 10) applies.

**10.6 Legacy consent.** A consent was given in 2024. From 13 May 2027 Kosha gives a fresh notice as soon as reasonably practicable (s.5(2)); the old consent remains until then.

**10.7 Revocation late on a Friday.** Withdrawal arrives on Friday 13 March 2026 at 22:00 IST. Kosha's suppression list is updated at once, so a send queued for Saturday is cancelled. The outer limit for all processors to stop is three working days. Saturday 14 March is a second Saturday and not a working day, so the three days are Monday 16, Tuesday 17 and Wednesday 18 March (assuming no Partner Bank holiday), and the limit ends on Wednesday 18 March.

## 11 Related documents

- LGL-POL-002 Privacy Notice
- MKT-POL-002 Marketing Communications Compliance Policy; MKT-SOP-005 TRAI DLT SMS Template Registration SOP
- LGL-GDL-008 Digital Lending Guidelines Compliance Note
- ONB-SOP-009 Minor Accounts SOP
