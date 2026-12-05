# TRAI DLT SMS Template Registration SOP

| Document control | |
|---|---|
| Document code | MKT-SOP-005 |
| Version | 1.0 |
| Status | Superseded |
| Effective date | 2024-03-04 |
| Review due | 2025-03-04 |
| Department | Marketing |
| Document type | SOP |
| Owner | Head of CRM |
| Approver | Chief Compliance Officer |
| Classification | Internal |
| Regulatory references | Telecom Commercial Communications Customer Preference Regulations, 2018 (TCCCPR) |
| Tags | trai, dlt, sms, header, template, consent, otp, tcccpr |

## Revision history

| Version | Date | Summary |
|---|---|---|
| 1.0 | 2024-03-04 | First issue under TCCCPR 2018. |

> Kosha Financial and Nilgiri Bank are fictional. The regulations cited are real; nothing here is legal or compliance advice.

## 1 Purpose

This SOP sets out how Kosha registers its sender identity, headers, content templates and consent templates on the Distributed Ledger Technology (DLT) platforms of the telecom access providers, so that every commercial SMS Kosha sends is delivered, correctly categorised and defensible on audit. It applies the Telecom Commercial Communications Customer Preference Regulations, 2018 (TCCCPR) together with Kosha's own house rules. Where this SOP states a limit and does not cite the regulation, the limit is Kosha's house rule and the Head of CRM may change it.

## 2 Scope

The SOP covers every SMS that Kosha, its aggregator or the Partner Bank sends to a Customer or prospect through a Kosha header. WhatsApp, e-mail and in-app push notifications are not carried on DLT; their consent and content rules are in MKT-POL-002 and LGL-POL-006. Campaign approval before any send is in MKT-SOP-003.

## 3 Definitions

| Term | Meaning in this SOP |
|---|---|
| Principal Entity | Kosha, the registered sender on the DLT platform |
| Header | The alphabetic sender ID shown to the recipient |
| Content Template | The registered message text with its variable placeholders; each template is linked to one header |
| Consent Template | The registered text used to ask a recipient for consent |
| Transactional message | A message sent to a Customer in response to a transaction the Customer initiated |
| Service message | A message about a product or service the recipient holds or has asked for, which is not promotional; implicit when the recipient is an existing Customer, explicit when it needs recorded consent |
| Promotional message | Any commercial message that promotes a product or service and is neither transactional nor a service message |
| UCC | Unsolicited commercial communication: a commercial message sent against the recipient's registered preference or without valid consent, or from an unregistered sender |

## 4 Roles and responsibilities

| Role | Responsibility |
|---|---|
| Head of CRM | Owns this SOP; is the authorised person on the DLT registration; approves headers and templates |
| CRM executive (maker) | Prepares and submits header, template and consent-template requests |
| CRM manager (checker) | Checks category and variable count before the approver sees the request |
| Chief Compliance Officer (or delegate) | Consulted on category disputes; signs the annual internal review |
| Data Protection Officer | Confirms the consent wording against LGL-POL-006 |
| Head of Marketing | Requests promotional templates and headers through the campaign brief in MKT-SOP-003 |

## 5 Sender and header registration

### 5.1 Principal Entity registration

Kosha is registered as a Principal Entity with each access provider it uses. The Head of CRM is the authorised person and the contact for the access providers. Registration is renewed with the provider whenever the authorised person changes.

### 5.2 Headers and naming

Under this SOP Kosha registers headers as six-letter alphabetic strings. The category of a message is carried by the registered template, not by a suffix on the header. As a house rule Kosha keeps one header per category so that a recipient can tell an alert from an offer at a glance:

| Header | Category | Used for |
|---|---|---|
| KOSHAP | Promotional | Festival offers, product campaigns |
| KOSHAS | Service | Statement ready, KYC update due, card dispatched |
| KOSHAT | Transactional | Debit and credit alerts, OTPs |

A Content Template is linked to one header. If the same wording is needed under two categories, two templates are registered.

### 5.3 Header lifecycle

Headers and templates that are not used stay active until Kosha withdraws them. The Head of CRM reviews the list once a year and withdraws any header unused for 12 months. A seasonal header therefore normally stays registered between seasons and needs no reactivation request.

## 6 Content template registration

### 6.1 Template structure and variable limits

| Limit | Value (Kosha house rule) |
|---|---|
| Variables per template | Up to 5 |
| Characters per variable | No limit set |
| Fixed text | Not less than 40% of the message at its maximum length |
| More than 5 variables | Exception granted by the Head of CRM in writing |

A template that fails the 40% test is returned to the maker.

### 6.2 Registration steps

1. The maker drafts the template, assigns the category and header, and marks each variable.
2. The checker confirms the category against section 7 and counts the variables.
3. The Head of CRM approves, and the maker submits on the DLT portal of every access provider Kosha uses.
4. The platform returns a template ID; the maker records it on the campaign brief or the product notification register.
5. No campaign may reference a template that has no recorded template ID (MKT-SOP-003, stage 3).

## 7 Categories of message

### 7.1 Choosing the category

| Category | Header | Consent needed | Kosha example |
|---|---|---|---|
| Transactional | KOSHAT | None | "INR 5,000 debited from your account"; payment OTP |
| Service, implicit | KOSHAS | None; recipient is an existing Customer | Statement ready; KYC update due; card dispatched |
| Service, explicit | KOSHAS | Explicit consent recorded on the DLT consent register | A message to someone who is not yet a Customer, for example a `prospect` who has started onboarding |
| Promotional | KOSHAP | Registered preference or explicit consent | Festival loan offer |

A bank alert is transactional only when a Customer-initiated transaction triggered it.

### 7.2 OTPs

Kosha registers one OTP template on the transactional header (KOSHAT) for payments and one for logins. This SOP sets no time limit between the Customer's action and the delivery of the OTP: an OTP that is delivered late because of an operator delay is still sent under the transactional template.

### 7.3 Mixed content

A message that contains any promotional element is a promotional message. Adding "also get ₹100 cashback on your next spend" to a debit alert makes the whole message promotional; it may not be sent on KOSHAT.

## 8 Consent

### 8.1 Consent templates and the consent register

Promotional consent is acquired digitally through a registered Consent Template that states the scope of the consent and Kosha's brand name. Consent is recorded on the DLT consent register and mirrored in Kosha's consent records under LGL-POL-006.

### 8.2 Revocation

On revocation Kosha stops promotional sends at once. This SOP fixes no waiting period before Kosha may ask the Customer again; CRM's house practice is to ask once only, through the app preference screen, and never by SMS.

### 8.3 Closed Customers

As a Kosha house rule, a Customer whose status is `closed` is excluded from all promotional sends, and CRM treats that Customer's consent as ended with the account.

## 9 URLs, traceability and send controls

### 9.1 URLs and call-back numbers

As a house rule Kosha uses links on `kosha.example` only; URL shorteners are not used. CRM checks every link in a template before submission.

### 9.2 Aggregator

Messages are sent through Kosha's registered aggregator. CRM keeps the aggregator's registration details with the DLT records.

### 9.3 Promotional window and scheduling

Promotional messages may be sent only inside the promotional window that applies to them. This SOP does not restate the hours: CRM reads the window configured on the DLT platform, and the messaging platform refuses to release promotional messages outside it. The last batch of a send is scheduled to begin at least 60 minutes before the window closes. A message that misses the window is held and not re-sent under a different category.

## 10 Compliance lifecycle

### 10.1 Annual review

Each January the Head of CRM reviews every registered header, template and consent template, removes unused items and records the review for the Chief Compliance Officer. This is an internal control.

### 10.2 Blacklisting and suspension

If an access provider suspends or blacklists a Kosha header, the Head of CRM contacts the provider the same day, tells the Chief Compliance Officer, and holds the affected campaigns. Kosha shall never borrow another sender's header to continue sending.

### 10.3 Complaints

Complaints about unsolicited messages reach Kosha through the access providers or through Customer support. CRM investigates each within 2 working days and records the root cause; repeated complaints about one template lead to its suspension pending review.

## 11 Worked examples and edge cases

1. **OTP delivered 35 minutes after the payment.** A Customer starts a payment at 14:00 IST; because of a delivery retry the OTP leaves Kosha at 14:35 IST. Under this SOP it is still sent on the KOSHAT payment OTP template; no time limit applies.
2. **Four-variable template.** A loan offer template has the variables name, amount, rate and link. Four variables are within the house limit of five, so the checker approves it if the fixed-text share is at least 40%. With 50 fixed characters and four variables of 30 characters each, the share is 50 / 170 = 29.4%: returned. With 90 fixed characters it is 90 / 210 = 42.9%: accepted.
3. **Seasonal header idle for 100 days.** KOSHAP last carried traffic on 3 March; by 11 June it has been idle 100 days. It stays active and can be used for the next campaign without a request; it is withdrawn only after 12 months of non-use.
4. **One template, two headers.** Marketing asks for identical wording on KOSHAP and KOSHAS. Refused: a template links to one header. Register two templates.
5. **Opt-out and opt-in.** A Customer revokes promotional consent on 10 November. No waiting period is fixed in this SOP, but the CRM house practice is not to send any consent-seeking SMS; the Customer may switch the preference on in the app on 20 November, and promotional sends may then resume.
6. **Blacklisted header in Diwali week.** KOSHAP is blacklisted. The Head of CRM contacts the provider the same day and holds the campaign. Using a partner's header is not allowed.
7. **Six variables.** A cashback template needs six variables. It exceeds five; the Head of CRM may grant a written exception, recording the reason on the campaign brief.
8. **Mixed content.** A debit alert with a cashback line is promotional; it is held until the promotional window opens and checked for consent.

## 12 Records

CRM keeps, for the life of the header or template plus three years: the request, checker notes, template ID, access-provider approvals and rejections, consent-template text, the annual review and complaint investigations.

## 13 Related documents

MKT-SOP-003 (campaign approval and the DLT check stage); MKT-POL-002 (content and disclosure rules); MKT-PBK-004 (festive volumes and messaging limits); LGL-POL-006 (consent management); LGL-POL-002 (privacy notice).

## 14 Regulatory references

Telecom Commercial Communications Customer Preference Regulations, 2018, and the registration and consent requirements of the DLT platform of each access provider. Header, template and variable limits stated in sections 5 and 6 are Kosha's house rules.
