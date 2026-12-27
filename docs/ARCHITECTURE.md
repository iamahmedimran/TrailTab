# Architecture and data model

## Layers

1. **Native shell** — build.py creates an Activity and embedded WebView; enables JavaScript and DOM storage, blocks network loads and disables ordinary file/content access. It loads the bundled HTML using the Android asset URL.
2. **Presentation and application logic** — assets/index.html contains responsive UI, trip and expense forms, filters, balances, charts, backup validation and exports.
3. **Persistence** — a JSON model in WebView localStorage. No backend, sign-in, advertising, tracking SDKs or network permissions are declared. Clearing app data or uninstalling may remove records; export backups before doing so.
4. **PDF export** — canvas-based report pages are encoded as JPEG images and assembled into a PDF, then passed to the native bridge. The Activity uses Android's document picker to write to a user-selected destination. Browser mode uses its download mechanism. Reports are raster-based, not searchable text PDFs.

## Core entities

| Entity | Important fields |
|---|---|
| Trip | id, name, currency, budget, people, expenses, settlements |
| Person | id, name |
| Expense | title, amount, payer, category, split method, shares, date, time, UTC offset, payment method |
| Settlement | from, to, amount, date/time, UTC offset, optional payment method |

Amounts are integer minor units according to a currency's precision; a trip cannot mix currencies. Equal splits distribute the remainder deterministically. Custom splits must sum to the expense. A member balance equals amount paid minus allocated share plus settlements sent minus settlements received. Balance sum must be zero. Settlements are excluded from spending totals to avoid double counting.

## Trust boundaries

The WebView loads local assets and has no network permission. Exported PDFs and backups leave the private app context only by user action. The save bridge is intended only for locally bundled content. The app does not implement device-wide encryption, multi-device synchronization or authentication. The bespoke native wrapper is generated, not a conventional Gradle project; Android device and official toolchain validation are required before release.
