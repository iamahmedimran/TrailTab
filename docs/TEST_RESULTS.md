# Final beta 2 verification

Eight JavaScript suites passed on the supplied final source. Source inspection confirmed three report choices and `margin-top:8px`. Device rendering, official bundletool validation, and independent binary signature verification were not performed in this packaging session.

```text
RUN test_logic.js
PASS: expense totals, exact share conservation, settlement direction, persistence and restore validation, rendering functions
RUN test_methods.js
PASS: optional method, 3 options, edit and clear, settlement, legacy backup, validation and balances
RUN test_payers.js
PASS: any member can pay, payer may be excluded from split, payer filter, existing BDT values, three-decimal KWD, whole-unit VND/KRW, 120 unique currency choices, restore validation
RUN test_receipt.js
PASS: button, developer page, all 74 itemized expenses, multi-page output and native save bridge invocation; pages: [33m20[39m
RUN test_reports.js
PASS: both PDF exports, totals, grouped amounts, chart marks, 84 expense rows, repeat headers and empty trip
RUN test_time.js
PASS: device date/time, +06:00 timezone, auto timestamp at save, manual historic entry, settlement timestamps, old records and balance conservation
RUN test_v18.js
PASS: percentage allocation, rounding, invalid percentages, payment layout markup and currency search field
RUN test_v19.js
PASS: currency list/search/selection, back/exit logic, persisted appearance
PASS: 8 automated suites.

```
