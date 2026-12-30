# Changelog

## v1.12 — Final build candidate
- Source adds compatibility improvements for older WebViews (reported in the supplied changelog: Chromium 78, 79, 80, 88, 92 and 106). The release manifest retains Android 7+ (API 24) for Play automatic protection. Before, forms did not open below version 87 and the visual PDF failed below 92.
- Android: calm start without motion on low-memory phones or after an unexpected close; clear message when WebView is missing or too old; very large system text no longer breaks the layout; the keyboard no longer covers fields.
- build.py now adds the older JAR signature too, which Android 5 and 6 need.
- Fix (Android): photos picked from the gallery for a cash memo were lost when the gallery returned them as a multi-selection. HEIC photos now work too.
- New: separate Take photo and Gallery buttons for cash memos. No extra permissions.
- The Android shell is now Java source instead of hand-assembled bytecode, with its own tests.
- 3D: much softer glow.
- Android: if the WebView's page process crashes or is removed to free memory, the page reopens instead of the app closing. After an unexpected close, the next start shows the reason with a Share button (nothing is sent automatically).
- Fix (Android): the app closed on phones whose graphics driver could not run the detailed 3D. The scenes are now rendered beforehand and played as pictures, so the app uses no WebGL. The page and the APK are larger as a result.
- Android: large photos are reduced before the page loads them.
- New: detailed 3D scenes, still offline, with textured physically based materials, shadows, planar reflections and soft light. Remodelled island and suitcase; the wallet, swap, compass, Add button, trip and category badges and avatars are now 3D too.
- New: cash memo / receipt photos on expenses (up to 4), with a full-screen viewer, evidence pages in the Detailed Expenses PDF, and a backup file that includes them.
- New: 3D travel scenes and motion, with still-image mode on low-memory devices or after unexpected closure.
- Friendlier dates and times everywhere: lists show "Dec 30, 6:28 PM (Cash)", date fields show "Dec 30, 2026" instead of a country-dependent order, PDFs keep the year and time zone.
- The big home card opens your trips, and the cards inside a trip open Insights and Balances. Removed the "Expenses logged" and "Open settlements" cards from the home screen.
- Fix: counts read correctly in the singular ("1 record", "1 person").
- Removed the duplicate Settings button at the top; Settings stays in the bottom bar.
- New: settle while saving an expense ("Settle now": one person, several or everyone) and settle all suggested payments in one step from Balances. Settlements made with an expense follow its edits and deletion.
- Redesign: beach-colour look (deep sea, green, foam blue, sand, pebble) with large cards, glossy icon badges, raised buttons and a floating bar with a centre Add button, in dark (default) and light themes; PDFs use the same colours. Screens and features are unchanged.
- New: Poppins and Hind Siliguri (Bangla) typefaces and Lucide line icons, embedded for offline use; licences in `assets/FONT_LICENSE.txt`.
- Android: native photo picker and generic Save As (`saveFile`) in the generated shell. Needs testing on a device.
- Fix: switching an existing equal or custom split to Percentage no longer shows money amounts as percentages.
- Fix: a failed save is rolled back, so retrying no longer creates duplicate records.
- Fix: the app opens when browser storage is blocked or damaged; a copy of damaged data is kept under `trailtab.v1.damaged`.
- Security: backups with non-numeric percentages are rejected and the values are escaped (script injection).
- Fix: analytics PDF - donut total fits its ring, one-day cumulative chart shows its point, long axis labels stay on the page, headings stay with their content.
- Fix: Remove and delete links use the danger colour.
- `docs/index.html` updated to match `assets/index.html`; all browser suites now run with `--browser`.

- Release configuration: version name 1.12, version code 14, minSdk 24 and targetSdk 36, unchanged application ID.

# TrailTab v1.10 Beta 2 — Advanced Reports

- Three separate PDF reports: Detailed Expenses, Overall Balance Sheet and Advanced Visual Analytics.
- Single report selector and Download PDF button, with 8 px vertical spacing.
- Compact overall expense ledger restored.
- Dynamic category, spending trend, cumulative spending, member and payment-method charts; expense rankings, distribution, weekday intensity and statistical observations.
- Companion layout improvements; existing offline storage, percentage splitting, currency search and Light/Dark modes retained.

Version name: 1.10. Version code: 11. Tag: `v1.10.0-beta.2`.

Eight JavaScript regression suites passed on the supplied final source. Physical Android testing, official bundletool validation and production signing remain pending. The supplied binaries are development builds; back up trips before replacing a differently signed installation. Forecasting, treemap, scatter, full time-of-day heatmap and graphical settlement network are not implemented.

## Earlier v1.10 beta (superseded)
# TrailTab v1.10 — Financial Reporting & UI Update
Version code 11. Development-signed beta.
- Companion rows use a dedicated grid; removal requires confirmation and existing transaction protection remains.
- One PDF export combines itemized expenses and allocations, member balances, payment history, suggested settlements and visual analytics, with continuous page numbering.
- Analytics include category donut, daily line chart, payment-method stacked bar, budget and member comparison bars.
- Light/Dark, developer portrait and offline storage retained.
Validation: eight existing JavaScript suites passed, including updated combined-report assertions; local APK v2 signature and AAB JAR signature verified. Canvas charts and layout require physical device testing; official Bundletool validation pending. New development certificate: backup before uninstalling a differently signed version. No GitHub publication performed.

## v1.9
- Search inside currency dropdown; all 120 choices shown initially.
- Android Back confirmation at home.
- Persistent light and dark appearance.

## 1.7 (version code 8)
- In-app privacy information and Play Store submission materials.
- Includes all prior expense-tracking features: multi-trip management and budget, multiple payers, expanded currencies, local timestamps, optional payment methods, balances, charts and PDF exports.
- Repository package: automated test runner, signing material excluded, public certificate, CI configuration, technical documentation and manual release checklist.

## Earlier development milestones
- Detailed receipt with actual payer and payment timestamp.
- Optional cash, card and bank transfer.
- Visual PDF report and compact overall balance sheet.
- Offline trip/member management, expense splitting, settlement and backup/restore.

## 1.8
- Fix payment history layout; add currency search and percentage splitting.

V1.9 appearance revision: two choices (Light, Dark); embedded offline developer portrait.
