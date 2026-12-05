# TRAI DLT SMS Template Registration SOP

| Document control | |
|---|---|
| Document code | MKT-SOP-005 |
| Version | 2.0 |
| Status | Effective |
| Effective date | 2026-10-19 |
| Review due | 2027-10-19 |
| Department | Marketing |
| Document type | SOP |
| Owner | Head of CRM |
| Approver | Chief Compliance Officer |
| Classification | Internal |
| Regulatory references | Telecom Commercial Communications Customer Preference Regulations, 2018 (TCCCPR), as amended; Telecom Commercial Communications Customer Preference (Second Amendment) Regulations, 2025 (1 of 2025), 12 February 2025, regs 2(au), 2(bt), 2(bw), Schedule-I items 2(1), 3 and 4; Telecom Commercial Communications Customer Preference (Third Amendment) Regulations, 2026 (05 of 2026), 18 September 2026, regs 2(h), 2(bh), 4 and 21A; TRAI Directions of 28 October 2024 and 30 November 2024 on message traceability and URL whitelisting |
| Tags | trai, dlt, sms, header, template, consent, otp, tcccpr |

## Revision history

| Version | Date | Summary |
|---|---|---|
| 2.0 | 2026-10-19 | Re-based on the Second Amendment of 12 February 2025 (header suffixes, variable limits, 30-minute transactional rule, 90-day deactivation, 90-day re-consent bar, annual self-certification, traffic suspension) and the Third Amendment of 18 September 2026 (OTP and service-message definitions, 7-day explicit consent for service messages, A2P voice declaration). |
| 1.0 | 2024-03-04 | First issue under TCCCPR 2018. |

> Kosha Financial and Nilgiri Bank are fictional. The regulations cited are real; nothing here is legal or compliance advice.

## 1 Purpose

This SOP sets out how Kosha registers its sender identity, headers, content templates and consent templates on the Distributed Ledger Technology (DLT) platforms of the telecom access providers, so that every commercial SMS Kosha sends is delivered, correctly categorised and defensible on audit. It applies the Telecom Commercial Communications Customer Preference Regulations, 2018 (TCCCPR) as amended by the Second Amendment Regulations of 12 February 2025 and the Third Amendment Regulations of 18 September 2026. Kosha applies the changes made by the Third Amendment from the effective date of this version, 19 October 2026.

## 2 Scope

The SOP covers every SMS that Kosha, its aggregator or the Partner Bank sends to a Customer or prospect through a Kosha header, and outbound application-to-person (A2P) voice calls. WhatsApp, e-mail and in-app push notifications are not carried on DLT; their consent and content rules are in MKT-POL-002 and LGL-POL-006. Campaign approval before any send is in MKT-SOP-003.

## 3 Definitions

| Term | Meaning in this SOP |
|---|---|
| Principal Entity | Kosha, the registered sender on the DLT platform |
| Header | The alphanumeric sender ID shown to the recipient |
| Content Template | The registered message text with its variable placeholders; exactly one template is linked to exactly one header |
| Consent Template | The registered text used to ask a recipient for consent, sent from a consent-seeking short code of the form 127xxx |
| Transactional message | A message sent to a Customer in response to a transaction the Customer initiated, within 30 minutes of that initiation |
| Service message | A message about a product or service the recipient holds or has asked for, which is not promotional; includes OTPs used for authentication |
| Promotional message | Any commercial message that promotes a product or service and is neither transactional nor a service message |
| UCC | Unsolicited commercial communication: a commercial message sent against the recipient's registered preference or without valid consent, or any commercial message from an unregistered sender |

## 4 Roles and responsibilities

| Role | Responsibility |
|---|---|
| Head of CRM | Owns this SOP; is the authorised person on the DLT registration; approves headers and templates |
| CRM executive (maker) | Prepares and submits header, template and consent-template requests |
| CRM manager (checker) | Checks category, variable count and fixed-text share before the approver sees the request |
| Chief Compliance Officer (or delegate) | Records the written justification when a template has more than three variables; signs the annual self-certification |
| Data Protection Officer | Confirms the consent wording against LGL-POL-006 |
| Head of Marketing | Requests promotional templates and headers through the campaign brief in MKT-SOP-003 |

The approver of a header or template shall never be the person who recorded its justification.

## 5 Sender and header registration

### 5.1 Principal Entity registration

Kosha is registered as a Principal Entity with each access provider. Registration needs physical verification of Kosha's registered office in Bengaluru, biometric authentication of the authorised person (the Head of CRM) and linkage to one unique mobile number held by that person. The Head of CRM shall be re-authenticated whenever the authorised person changes.

### 5.2 Headers and naming

A header is an alphanumeric string of up to 11 characters that is not allocated by the Department of Telecommunications for another purpose. Its type is shown by a suffix:

| Suffix | Type | Kosha example | Used for |
|---|---|---|---|
| `-P` | Promotional | KOSHAF-P | Festival offers, product campaigns |
| `-S` | Service | KOSHAF-S | Statement ready, KYC update due, card dispatched, authentication OTPs |
| `-T` | Transactional | KOSHAF-T | Debit and credit alerts, OTP for a payment within 30 minutes |
| `-G` | Government | KOSHAF-G | Messages sent on a government direction only |

A Content Template links to only one header. If the same wording is needed under two categories, two templates and two headers are registered; one template is never shared across `-P` and `-S`.

The approver of a header request reviews the justification against the number of headers and templates already allotted to Kosha and the number blacklisted, as Schedule-I requires. A request to add a header for a new purpose is raised through the CRM manager and logged against the campaign or product brief that needs it.

### 5.3 Header lifecycle

A header or template that has not carried traffic for 90 days (or the period the Authority sets) is deactivated automatically by the access provider. It can be reactivated on request. Seasonal headers are therefore reactivated deliberately: CRM files the reactivation request at least 10 business days before the campaign's first send and records the date on the campaign brief.

## 6 Content template registration

### 6.1 Template structure and variable limits

| Limit | Value |
|---|---|
| Variables per template | 3 by default |
| Characters per variable | 30 |
| Fixed text when a template has more than 3 variables | At least 30% |
| More than one contiguous variable of the same type | Only with recorded justification |
| Unused template deactivated after | 90 days |

A template with more than three variables is permitted only in special circumstances. It needs (a) a written justification recorded by an authority other than the approver (at Kosha, the Chief Compliance Officer or a delegate), (b) the purpose of each variable tagged in advance, and (c) at least 30% fixed characters. Kosha measures the 30% at the maximum length of every variable, which is the conservative reading: fixed characters divided by fixed characters plus the sum of all variable maximum lengths.

### 6.2 Registration steps

1. The maker drafts the template, assigns the category and header, and tags each variable's purpose (name, amount, date, reference, link).
2. The checker confirms the category against section 7, counts variables, and computes the fixed-text share when there are more than three.
3. For more than three variables, the Chief Compliance Officer or delegate records the justification on the request.
4. The Head of CRM approves, and the maker submits on the DLT portal of every access provider Kosha uses.
5. The platform returns a template ID; the maker records it on the campaign brief or the product notification register.
6. No campaign may reference a template that has no recorded template ID (MKT-SOP-003, stage 3).

## 7 Categories of message

### 7.1 Choosing the category

| Category | Header | Consent needed | Kosha example |
|---|---|---|---|
| Transactional | `-T` | None | "INR 5,000 debited from your account"; payment OTP within 30 minutes of initiation |
| Service, existing Customer | `-S` | No explicit consent | Statement ready; KYC update due; card dispatched |
| Service, explicit | `-S` | Explicit consent through the Consent Register, valid 7 days and renewable | A message that facilitates a transaction for someone who is not yet a Customer, for example a `prospect` who has started onboarding |
| Promotional | `-P` | Registered preference or explicit consent | Festival loan offer |
| Government | `-G` | None | Only on a government direction |

A bank alert is transactional only when a Customer-initiated transaction triggered it. A credit received from a third party is a service message, not a transactional one.

### 7.2 OTPs

An OTP sent for a transaction the Customer started is transactional only if it is sent within 30 minutes of that initiation. After 30 minutes it is a service message. An OTP used to authenticate a login or a device is a service message at any time. Kosha therefore registers two OTP templates: a payment OTP on the `-T` header and an authentication and late-OTP template on the `-S` header, and the messaging platform routes by the time elapsed since the Customer's initiation.

### 7.3 Mixed content

A message that contains any promotional element is a promotional message. Adding "also get ₹100 cashback on your next spend" to a debit alert makes the whole message promotional; it may not be sent on a `-T` header.

## 8 Consent

### 8.1 Consent templates and the Consent Register

Promotional consent is acquired digitally through a registered Consent Template, sent from a 127xxx short code. The template states the scope of the consent and Kosha's brand name, and the confirmation message tells the recipient how to revoke. Consent is recorded in the DLT Consent Register and mirrored in Kosha's consent records under LGL-POL-006.

### 8.2 Revocation and the 90-day bar

On revocation Kosha stops promotional sends at once. Kosha shall not seek consent again until 90 days after the revocation. A Customer who opts in again on their own, for example by switching the preference on in the app, may be messaged; Kosha shall not solicit that opt-in during the 90 days.

### 8.3 Closed Customers

The provision under which consent ended with the contract has been deleted by the Third Amendment. Kosha nevertheless excludes a Customer whose status is `closed` from promotional sends unless the person has consented afresh after closure. That is Kosha's own rule, not a regulatory consequence.

## 9 URLs, traceability and send controls

### 9.1 URLs and call-back numbers

Every URL, APK link, OTT link and call-back number in a message is scrubbed against whitelists that Kosha uploads, with an undertaking that none is malicious. Kosha uses links on `kosha.example` only; URL shorteners are not used. A message with a non-whitelisted link is blocked by the access provider.

### 9.2 Message traceability

Following the TRAI Directions of October and November 2024, every message carries a declared chain from Kosha (principal entity) through its aggregator (telemarketer) to the access provider. A message with an undefined or mismatched chain is rejected. CRM updates the chain on the DLT portal before the first send through a new aggregator.

### 9.3 Promotional window and scheduling

Promotional messages may be sent only inside the promotional window that applies to them. This SOP does not restate the hours: CRM reads the window configured on the DLT platform and notified by TRAI, and the messaging platform refuses to release promotional messages outside it. The last batch of a send is scheduled to begin at least 60 minutes before the window closes. A message that misses the window is held and not re-sent under a different category.

### 9.4 A2P voice calls

Kosha declares outbound A2P voice use to the access provider before the first call of a campaign, as the Third Amendment requires.

## 10 Compliance lifecycle

### 10.1 Annual self-certification

Kosha self-certifies annually its registration details, headers, content templates and consent templates. A sender that does not self-certify faces suspension of its headers and templates. Kosha's internal deadline is 28 February each year, a month ahead of the financial year-end, and the Chief Compliance Officer signs.

### 10.2 Blacklisting and traffic suspension

When a header is blacklisted, the sender's traffic is suspended until a review of all its headers and templates has been recorded or for 7 days, whichever is earlier. For repeat violations, the sender is blacklisted across all access providers for at least 1 year. Kosha shall never borrow another sender's header to continue sending; using another sender's header is misuse.

### 10.3 Complaints

A recipient must complain about a UCC within 7 days of receiving the message. The access provider tells the sender immediately on a complaint. Kosha's CRM team investigates within 2 business days and records the root cause; repeated complaints about one template lead to its suspension pending review.

## 11 Worked examples and edge cases

1. **OTP at minute 35.** A Customer starts a payment at 14:00 IST; because of a delivery retry the OTP leaves Kosha at 14:35 IST. Thirty minutes have passed, so it is a service message and goes on the `-S` template. The same OTP at 14:25 IST would be transactional on the `-T` header.
2. **Four-variable template.** A loan offer template has the variables name, amount, rate and link. Four variables exceed the default of three. The Chief Compliance Officer's delegate records the justification, each variable is tagged, and the fixed-text share is checked. With 50 fixed characters and four variables of 30 characters each, the share is 50 / (50 + 120) = 29.4%: rejected. With 60 fixed characters it is 60 / 180 = 33.3%: accepted.
3. **Seasonal header unused for 100 days.** KOSHAF-P last carried traffic on 3 March 2027; by 11 June 2027 it has been idle 100 days and is deactivated. For a campaign starting 1 September, CRM files reactivation at least 10 business days earlier.
4. **One template, two headers.** Marketing asks for the identical wording on KOSHAF-P and KOSHAF-S. Refused: a template links to one header. Register two templates, and check that the wording is genuinely suitable for each category.
5. **Opt-out and opt-in.** A Customer revokes promotional consent on 10 November. A campaign proposes asking again on 8 January (59 days later): barred. The earliest date to ask is 8 February. If the Customer switches the preference back on in the app on 20 November, Kosha may message them, but must not have solicited it.
6. **Blacklist during Diwali week.** A Kosha promotional header is blacklisted. Traffic stops until the review is recorded or 7 days pass, whichever is earlier. CRM does not move the campaign to a partner's header. A second, separately registered Kosha header is used only if registered beforehand.
7. **Missed certification.** The annual self-certification is not filed by 31 March. The headers and templates face suspension; Compliance escalates the same day.
8. **Mixed content.** A debit alert with a cashback line is promotional; it is held until the promotional window opens and checked for consent.
9. **Link shortener.** A template includes a shortened link that is not whitelisted: the message is blocked. Replace it with a `kosha.example` link and whitelist it.

## 12 Records

CRM keeps, for the life of the header or template plus three years: the request, checker notes, justification, template ID, access-provider approvals and rejections, consent-template text, the annual self-certification and complaint investigations.

## 13 Related documents

MKT-SOP-003 (campaign approval and the DLT check stage); MKT-POL-002 (content and disclosure rules); MKT-PBK-004 (festive volumes and messaging limits); LGL-POL-006 (consent management); LGL-POL-002 (privacy notice); CMP-GDL-007 (regulatory reporting calendar).

## 14 Regulatory references

TCCCPR 2018 as amended; Second Amendment Regulations of 12 February 2025 (regulation 2(bt), the 30-minute transactional definition; Schedule-I items 2(1), 3(i)-(l) and 4(1)(h)-(i), 4(2)(g)-(k), 4(4)(f)); Third Amendment Regulations of 18 September 2026 (regulation 2(h), authentication OTPs as service messages; regulation 2(bh)); TRAI Directions of 28 October 2024 and 30 November 2024.
