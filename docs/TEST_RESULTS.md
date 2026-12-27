# Verification report — 27 December 2026

| Check | Result |
|---|---|
| test_logic.js | PASS |
| test_methods.js | PASS |
| test_payers.js | PASS |
| test_receipt.js | PASS (74 itemized expenses; 20 pages in mocked renderer) |
| test_reports.js | PASS (84 expense rows, pagination, totals, empty data) |
| test_time.js | PASS |
| Development APK build | PASS |
| Independent APK verifier | PASS — v2 RSA signature, certificate key, content digest, ZIP, DEX checksum and manifest length |
| Development AAB build | PASS — ZIP integrity and Java JAR signature verification |
| Playwright mobile browser | BLOCKED in this environment — installed Chromium launcher had no executable; suite included for CI or local execution |
| Official bundletool validation | NOT RUN |
| Android phone/emulator, Play-generated APK | NOT RUN |
| Google Play review | NOT SUBMITTED |

The generated development certificate is self-signed; jarsigner emitted trust-chain and timestamp warnings. The signature verification itself succeeded. This is not official Android packaging certification, an independent security audit or evidence of Play approval.

Re-run the tests using the README instructions. The CI workflow has been supplied but has not yet run on GitHub. Native Android UI, storage access and PDF save picker require the manual acceptance tests.

## v1.9
Eight Node regression suites passed. APK custom v2 signature and ZIP/DEX integrity checks passed; AAB JAR signature verified. Browser navigation blocked by environment policy; real Android and official Bundletool validation pending.

Final Light/Dark and portrait revision: eight Node suites rerun successfully (TZ=Asia/Dhaka); APK custom verifier and AAB jarsigner passed; both packaged HTML files match source. Physical device and Bundletool not tested.
