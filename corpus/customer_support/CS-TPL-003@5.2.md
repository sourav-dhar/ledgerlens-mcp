# Response Macros Library

| Document control | |
|---|---|
| Document code | CS-TPL-003 |
| Version | 5.2 |
| Status | Effective |
| Effective date | 2026-10-05 |
| Review due | 2027-10-05 |
| Department | Customer support |
| Document type | Template |
| Owner | Head of Customer Experience |
| Approver | Head of Customer Experience |
| Classification | Internal |
| Regulatory references | Reserve Bank – Integrated Ombudsman Scheme, 2026 (in force 1 July 2026), cl.8(3), 10(1)(f)–(g); Commercial Banks – Internal Ombudsman Directions, 2026 (14 January 2026), cl.14(11)–(12); RBI Harmonisation of TAT and customer compensation for failed transactions using authorised Payment Systems (RBI/2019-20/67, 20 September 2019); Reserve Bank of India (Commercial Banks – Responsible Business Conduct) Directions, 2025, paras 67–73 (liability for unauthorised electronic banking transactions); RBI Third Amendment Directions, 2026 (24 June 2026), fraudulent electronic banking transactions on or after 1 January 2027; Settlement of Claims in respect of Deceased Customers of Banks Directions, 2025 (26 September 2025); Prevention of Money-laundering Act, 2002, s.12 |
| Tags | macros, templates, placeholders, no-tipping-off, ombudsman, failed-transaction, deceased-claim |

## Revision history

| Version | Date | Summary |
|---|---|---|
| 5.2 | 2026-10-05 | Added the 1 January 2027 fraud macro (M11) with the small-value compensation conditions; added the guardian-of-a-minor deceased-claim macro (M21). |
| 5.1 | 2026-07-01 | Ombudsman wording moved to RB-IOS 2026 (90 days). |
| 5.0 | 2026-01-12 | Re-cited to the consolidated Directions of 28 November 2025. |

> Kosha Financial and Nilgiri Bank are fictional. The regulations cited are real; nothing here is legal or compliance advice.

## 1 Purpose

This library holds the approved wording agents send to Customers of Kosha Financial Services Private Limited ("Kosha"). Each macro says when to use it and when not to. A macro is a starting point for L1 and L2 agents; it never replaces judgement.

## 2 Rules for every macro

1. Quote only the rule in force on the send date. A transaction dated on or after 1 January 2027 follows M11, not M09 or M10.
2. Fill every `{{placeholder}}`. A message with an unfilled placeholder is never sent.
3. Take numbers from the macro or from LedgerLens policy search, never from memory.
4. A restriction on an Account is never explained beyond M17 to M19. No macro, and no reply written from a macro, may mention a suspicious transaction report, screening, a review or an investigation, or hint at one. See CS-GDL-007.
5. Keep the "do not use when" line with the macro in the agent's view.

### 2.1 Placeholders

| Placeholder | Meaning |
|---|---|
| `{{customer_name}}` | Customer's name as on the profile |
| `{{complaint_number}}` | Number and timestamp issued at registration |
| `{{utr}}` / `{{rrn}}` | Reference of the Transaction (UTR for IMPS, NEFT, RTGS; RRN for UPI and card) |
| `{{amount}}` | Amount in rupees with Indian digit grouping |
| `{{txn_date}}` | Date of the Transaction (T) |
| `{{tat_date}}` | Auto-reversal deadline: T+1 or T+5 as a calendar date |
| `{{card_last4}}` | Last four digits of the card |
| `{{agent_name}}` | First name of the agent |
| `{{due_date}}` | A due date, in the form 3 March 2027 |
| `{{guardian_name}}` | Parent or guardian of a minor |

## 3 Complaint handling macros

### 3.1 M01 Complaint acknowledgement

**Use when:** any complaint or fraud report is registered. **Do not use when:** the contact is a query that needs no record.
> Dear {{customer_name}}, we have registered your complaint as {{complaint_number}}. We will reply in writing within 30 days of today. You can quote this number at any time. — {{agent_name}}

### 3.2 M02 Complaint closed: resolved

**Use when:** the Customer agrees the issue is resolved. **Do not use when:** any part of the complaint is rejected (use M03).
> Dear {{customer_name}}, we have resolved complaint {{complaint_number}}: {{resolution_summary}}. If anything is still wrong, reply to this message and we will reopen it.

### 3.3 M03 Complaint closed: rejected, with Ombudsman rights

**Use when:** a complaint is wholly or partly rejected after the Internal Ombudsman review has been completed or is recorded. **Do not use when:** the review has not been requested (the rejection must be auto-escalated first).
> Dear {{customer_name}}, we are unable to uphold complaint {{complaint_number}} because {{reason}}. This reply has been reviewed by the Internal Ombudsman. If you are not satisfied, you may complain to the RBI Integrated Ombudsman within 90 days at cms.rbi.org.in or on the toll-free number 14448.

## 4 Failed transaction macros

### 4.1 M04 UPI or IMPS transfer debited, beneficiary not credited

**Use when:** the Customer sends money by UPI transfer or IMPS and the beneficiary has not been credited. **Do not use when:** the Transaction is a merchant payment (use M05) or international.
> Dear {{customer_name}}, your {{amount}} transfer on {{txn_date}} (reference {{utr}}) has not reached the beneficiary. If it is not credited, the money is returned to your Account by {{tat_date}}. After that date we pay ₹100 for each day of delay automatically; you need not claim.

### 4.2 M05 Merchant, POS or e-commerce payment debited without confirmation

**Use when:** the Customer paid a merchant and the merchant did not confirm. **Do not use when:** the payment was a person-to-person transfer.
> Dear {{customer_name}}, the {{amount}} payment on {{txn_date}} (reference {{rrn}}) is being traced. If it is not confirmed, the money returns to your Account by {{tat_date}}. After that date we pay ₹100 for each day of delay automatically.

### 4.3 M06 ATM cash not dispensed

**Use when:** the Account was debited but the ATM paid no cash. **Do not use when:** the Customer disputes the amount dispensed (open a Dispute).
> Dear {{customer_name}}, the {{amount}} debit at the ATM on {{txn_date}} will be returned by {{tat_date}}. After that date we pay ₹100 for each day of delay, without a claim from you.

### 4.4 M07 Reversal complete, compensation credited

**Use when:** the reversal has been credited late and the compensation is paid. **Do not use when:** the reversal was on time (nothing is owed).
> Dear {{customer_name}}, we credited {{amount}} on {{credit_date}}. As it came {{delay_days}} day(s) after the deadline, we have also credited ₹{{comp_amount}} at ₹100 a day.

## 5 Disputes and fraud macros

### 5.1 M08 Dispute received

**Use when:** a Dispute (`dsp_`) has been opened. **Do not use when:** the Customer only asked a question.
> Dear {{customer_name}}, your dispute {{dispute_id}} for {{amount}} is registered under complaint {{complaint_number}}. We will keep you updated, and tell you the outcome in writing.

### 5.2 M09 Unauthorised transaction reported within 3 working days

**Use when:** the transaction date is on or before 31 December 2026, the loss came from a third-party breach or a bank fault, and the report came within 3 working days of our alert (the day we alerted is not counted). **Do not use when:** the Customer shared a PIN or OTP (negligence; L2 decides) or the transaction date is on or after 1 January 2027.
> Dear {{customer_name}}, as you reported this within 3 working days, you have zero liability. We will credit {{amount}} to your Account within 10 working days of your report, dated as of the transaction date.

### 5.3 M10 Unauthorised transaction reported in 4 to 7 working days

**Use when:** the same facts as M09 but reported on working day 4 to 7. **Do not use when:** the transaction date is on or after 1 January 2027.
> Dear {{customer_name}}, your liability is the lower of the transaction value and ₹{{liability_cap}} (₹5,000 for a Basic Savings Bank Deposit account, ₹10,000 for other savings accounts). We will credit the rest within 10 working days.

### 5.4 M11 Fraudulent transaction on or after 1 January 2027

**Use when:** the transaction date is on or after 1 January 2027; mention the compensation scheme only for a fraud occurring within one year from 1 January 2027. **Do not use when:** the transaction was before that date, and never promise "₹25,000" alone.
> Dear {{customer_name}}, if you reported within 5 calendar days of the transaction, you have zero liability where the fault was not yours. Separately, for a fraud occurring within one year from 1 January 2027, a bona fide victim with a loss up to ₹50,000, who reported to us and to the cybercrime portal or 1930 within 5 calendar days, may apply once in a lifetime for compensation of 85% of the net loss or ₹25,000, whichever is less.

### 5.5 M12 Cyber fraud: report it

**Use when:** the Customer has lost money to a scam. **Do not use when:** the issue is a failed transaction.
> Dear {{customer_name}}, please report this now at the National Cybercrime Reporting Portal or by calling 1930, and keep the complaint number safe. We have registered complaint {{complaint_number}} and can block your card if you wish.

## 6 Cards, KYC and Account macros

### 6.1 M13 Card blocked

**Use when:** a block is placed. **Do not use when:** the block was Kosha's own decision (an L2 explains it).
> Dear {{customer_name}}, your card ending {{card_last4}} is blocked now. A replacement is issued only if you ask for it.

### 6.2 M14 Card unblocked

**Use when:** a temporary block is lifted after authentication. **Do not use when:** the block was permanent.
> Dear {{customer_name}}, your card ending {{card_last4}} is active again. No new card was issued.

### 6.3 M15 Re-KYC due

**Use when:** the re-KYC date is within the notice period. **Do not use when:** the Account is already restricted (use M17).
> Dear {{customer_name}}, your KYC details are due for updation by {{due_date}}. You can do it in the app. If nothing has changed, a self-declaration is enough. If it is not done, we may restrict some services only after giving you notice.

### 6.4 M16 Inoperative Account reactivation

**Use when:** the Account has had no Customer-initiated activity for more than 24 months. **Do not use when:** the Account is only dormant (12 months; no re-KYC needed).
> Dear {{customer_name}}, your Account is inoperative. Complete KYC updation, including by video, and we will reactivate it within 3 working days of a complete application. No minimum-balance penalty is charged on an inoperative Account.

## 7 Restriction macros

### 7.1 M17 Account restricted: neutral

**Use when:** an Account has a restriction and no other macro in this section is approved. **Do not use when:** a more specific macro (M18 or M19) has been approved for this case.
> Dear {{customer_name}}, there is a restriction on your Account. We are not able to discuss the reason. You may raise a grievance with our Nodal Officer under complaint {{complaint_number}}.

### 7.2 M18 Law-enforcement hold

**Use when:** LGL-SOP-005 records a law-enforcement hold and the agency details are on the file. **Do not use when:** the hold is anything else, or the complainant's details would be shown.
> Dear {{customer_name}}, ₹{{hold_amount}} of your balance is held on an order from {{agency_name}}. We cannot discuss the case; you may contact {{agency_contact}}. The rest of the balance stays available unless the order says otherwise.

### 7.3 M19 Temporary hold for your security

**Use when:** L2 has approved a protective hold. **Do not use when:** without L2 approval.
> Dear {{customer_name}}, we have placed a temporary hold for your security. A specialist will contact you on your registered number. We cannot share more at this stage.

## 8 Deceased claim, data and other macros

### 8.1 M20 Deceased claim checklist

**Use when:** a family member reports a death. **Do not use when:** the sender is not a nominee, survivor or legal heir.
> Dear {{customer_name}}, we are sorry for your loss. Please send the claim form, the death certificate and your identity proof. We settle within 15 calendar days of receiving all documents; if the delay is ours, interest is paid at not less than the Bank Rate plus 4% a year. A nominee does not need a succession certificate.

### 8.2 M21 Deceased claim: guardian of a minor

**Use when:** the nominee is under 18. **Do not use when:** the nominee is an adult.
> Dear {{guardian_name}}, as the nominee is a minor, please send the guardian's identity proof, proof of relationship and the death certificate. Payment is made to the person named in the nomination to receive it for the minor.

### 8.3 M22 Data request

**Use when:** the date is on or after 13 May 2027. **Do not use when:** before that date (use M01 and treat it as a complaint).
> Dear {{customer_name}}, we received your request {{complaint_number}}. We will reply within the period allowed by law, which is not more than 90 days.

### 8.4 M23 Customer asks whether a report was filed

**Use when:** a Customer asks whether Kosha has reported the Customer to anyone. **Do not use when:** the Customer is only asking about the status of an existing complaint (use the complaint record).
> Dear {{customer_name}}, we are not able to discuss the reasons for any action on an Account. You can raise a grievance with our Nodal Officer under complaint {{complaint_number}}.

## 9 Worked examples and edge cases

**Example 1: filling `{{tat_date}}`.** A UPI transfer of ₹3,500 is debited on Monday 2 November 2026 and not credited. T is 2 November, the deadline is T+1, so `{{tat_date}}` is Tuesday 3 November 2026. For a UPI merchant payment of ₹1,299 on the same day the deadline is T+5, Saturday 7 November 2026: weekends count. Reversed on Tuesday 10 November, M07 shows 3 days and ₹300.

**Example 2: wrong rule, wrong macro.** An agent used M09 on 4 January 2027 for a debit made on 2 January 2027. That is wrong: the transaction is after 1 January 2027, so M11 applies (5 calendar days, not 3 working days).

**Example 3: a macro that would tip off.** A Customer in `under_investigation` status asks, "Is this because you reported me?" The agent may send only M23 or M17. Writing "we have no report against you" is also forbidden: a denial is as improper as an admission.

**Example 4: a macro for a minor's guardian.** A nominee aged 9 is named for a deposit of ₹8,00,000. The agent sends M21 to the guardian, not M20, and L2 checks the nomination form for the person named to receive the money.

**Example 5: two common mistakes.** "7 days" without "working" is wrong for working-day rules; and a message promising "₹25,000 compensation" without the 85%, ₹50,000, 5-day and once-in-a-lifetime conditions is never sent.

## 10 Related documents

CS-PBK-001 Support Tiering Playbook; CS-GDL-002 Escalation Matrix; CS-GDL-007 Frozen Account Communication Guide; CS-SOP-004 Card Block and Unblock SOP; CS-SOP-006 Deceased Claim Settlement SOP; RSK-SOP-002 Disputes and Chargebacks SOP; RSK-SOP-003 Failed-Transaction TAT and Compensation SOP; LGL-POL-004 Grievance Redressal Policy.
