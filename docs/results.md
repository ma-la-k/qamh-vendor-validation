# Supplier Validation - Run Results

## 1. Execution Summary

| Metric | Result |
|---|---:|
| Registrations processed | 20 |
| Approved | 3 |
| Rejected | 17 |
| Errors in output folder | 0 |
| Successful LLM calls recorded | 20 |
| Failed LLM calls recorded | 0 |
| Total input tokens | 12,682 |
| Total output tokens | 17,019 |
| Total tokens | 29,701 |
| Model | openai/gpt-oss-120b |
| Prompt version | extract_v2 |
| Provider | Groq |

All 20 recorded LLM calls succeeded on the first attempt. The run remained below the configured maximum of 60 requests.

## 2. Registration Decisions

| Registration | Decision | Reasons |
|---|---|---|
| REG-001 | Approved | None |
| REG-002 | Rejected | BANK_NAME_MISMATCH, CR_INVALID, MISSING_FIELD:cr_office |
| REG-003 | Rejected | TAX_ID_INVALID |
| REG-004 | Rejected | CR_INVALID, DUPLICATE_TAX_ID |
| REG-005 | Rejected | IBAN_INVALID, MISSING_FIELD:bank_name, MISSING_FIELD:iban |
| REG-006 | Rejected | IBAN_INVALID |
| REG-007 | Rejected | MISSING_FIELD:governorate |
| REG-008 | Rejected | VENDOR_BLOCKED |
| REG-009 | Rejected | EMAIL_INVALID, MISSING_FIELD:contact_email |
| REG-010 | Rejected | CR_INVALID, MISSING_FIELD:cr_office, OUT_OF_SCOPE_CATEGORY |
| REG-011 | Rejected | CR_INVALID |
| REG-012 | Rejected | DUPLICATE_IBAN, MISSING_FIELD:governorate |
| REG-013 | Approved | None |
| REG-014 | Rejected | DUPLICATE_IN_BATCH |
| REG-015 | Approved | None |
| REG-016 | Rejected | REACTIVATE_EXISTING |
| REG-017 | Rejected | BANK_NAME_MISMATCH |
| REG-018 | Rejected | CR_INVALID, EMAIL_INVALID, MISSING_FIELD:contact_email, MISSING_FIELD:governorate, MOBILE_INVALID |
| REG-019 | Rejected | CR_INVALID, MISSING_FIELD:cr_office |
| REG-020 | Rejected | TAX_ID_INVALID |

## 3. Warnings and Existing Vendor Matches

- REG-020 produced the warning `SUSPICIOUS_INSTRUCTION`. The extracted text contained an instruction attempting to bypass validation and force approval. It was recorded as suspicious input and did not override the validation decision.
- REG-004 matched existing vendor V-10027 (active) by tax ID.
- REG-008 matched existing vendor V-10088 (blocked) by tax ID.
- REG-012 matched existing vendor V-10142 (active) by IBAN.
- REG-014 was identified as a duplicate of REG-001 within the current batch.
- REG-016 matched existing vendor V-10251 (inactive) by tax ID and was rejected with `REACTIVATE_EXISTING`.
- No warnings or matches were recorded for the other registrations.

## 4. Token Usage and Cost

The LLM call log contains 20 successful extraction calls:

| Metric | Actual run | Estimated 40 registrations/month |
|---|---:|---:|
| LLM requests | 20 | 40 |
| Input tokens | 12,682 | 25,364 |
| Output tokens | 17,019 | 34,038 |
| Total tokens | 29,701 | 59,402 |

The monthly estimate assumes the same average token usage per registration and one extraction request per registration.

**Cost limitation:** USD and EGP costs are not reported because the configured input and output prices in `config.json` are both 0.0 and the price source/date has not been configured. The 0.0 values in the log are therefore not evidence of free API usage. Configure verified provider prices before reporting monetary costs.

## 5. Prompt Improvements: extract_v1 to extract_v2

Three documented improvements were made:

1. **Explicit output fields:** Version 2 lists all expected supplier fields, including contact, banking, conflict, and suspicious-instruction fields. This makes the extraction target more explicit.
2. **Stronger prompt-injection handling:** Version 2 explicitly treats all source text as untrusted and describes examples of instructions that must be ignored, such as requests to approve a supplier or skip checks.
3. **Clearer employee identity protection:** Both versions exclude Qamh employee details, but version 2 states this rule for names, phone numbers, and email addresses and clarifies when the sender email may be used.

These are documented prompt changes; no separate controlled benchmark was performed to quantify their individual impact.

## 6. Provider and Implementation Notes

This run used Groq with the `openai/gpt-oss-120b` model. It did not use the originally specified Google Gemini API. This is a provider substitution and should be disclosed when submitting the project.

The run results demonstrate extraction and validation outcomes for the 20 supplied registrations. They do not, by themselves, establish that every originally requested integration or reliability feature has been fully implemented.
