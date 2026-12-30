# Test plan — TrailTab 1.7

Automated coverage uses synthetic data. The scripts are executable source tests, not merely test descriptions.

| ID | Suite | Scenario | Expected result |
|---|---|---|---|
| T01 | logic | Load sample trip | Four expenses total 20,850 BDT |
| T02 | logic | Calculate member balances | Net balances sum to zero; suggested debts generated |
| T03 | logic | Record settlement | Sender balance increases, recipient balance decreases |
| T04 | logic | Allocate 100.01 across members | Shares equal 10,001 minor units |
| T05 | logic | Save and reload JSON | Expense list persists |
| T06 | logic | Malformed backup | Rejected |
| T07 | logic | Render insights and balances | Expected headings appear |
| T08 | payers | Select any member as payer | Correct payer saved and displayed |
| T09 | payers | Exclude payer from participants | Valid split; total preserved |
| T10 | payers | Filter by payer | Only matching expenses shown |
| T11 | payers | BDT, KWD, VND and KRW | Correct currency precision and rejected invalid decimals |
| T12 | payers | Currency dropdown | 120 unique entries; representative options visible |
| T13 | payers | Custom three-decimal split | Exact shares and zero net balance |
| T14 | time | Device time and timezone | Local date/time and UTC offset correct |
| T15 | time | Delay before saving | Automatic time refreshed at save |
| T16 | time | Manually edit historical time | Selected date and normalized time retained |
| T17 | time | Record settlement time | Automatic timestamp retained |
| T18 | time | Legacy record lacking time | Displays missing time; remains valid |
| T19 | methods | Blank, cash, card, bank transfer | All permitted values saved |
| T20 | methods | Edit and clear method | Selected value updates; blank allowed |
| T21 | methods | Settlement payment method | Saved and displayed |
| T22 | methods | Invalid method or legacy backup | Invalid option rejected; legacy accepted |
| T23 | receipt | Receipt and developer details | Export button available; developer info rendered |
| T24 | receipt | 74 itemized expenses | Multi-page receipt generated; all items represented |
| T25 | receipt | Native export interface | PDF filename and encoded bytes passed to bridge |
| T26 | reports | Aggregate categories, methods, days and members | Totals reconcile; balance sums to zero |
| T27 | reports | Visual report | Metrics, chart marks and headings present |
| T28 | reports | Overall sheet | Required columns, amounts, and expense-only rows |
| T29 | reports | 84 expenses, long descriptions | Pagination, repeat headers, final item present |
| T30 | reports | Empty trip | No-expenses message |
| T31 | browser | Mobile viewport sample → expense → settlement → insights | UI interactions succeed, no JS errors |
| T32 | browser | Reload after adding expense | Persisted data passes validation |
| T33 | APK verifier | Verify v2 signature, content digest, DEX checksums | Structural and signature checks succeed |
| T34 | AAB builder | Build, sign and verify archive | ZIP integrity and JAR signature verification succeed |

## Manual acceptance tests (pending on real Android devices)

| ID | Scenario | Pass criteria |
|---|---|---|
| M01 | Install on API 21, API 23 and API 36, launch offline | App launches, no crash; layout respects system bars |
| M02 | Create multiple trips / add and edit members | Correct data and isolation per trip |
| M03 | Equal/custom split, payer other than self, invalid amount | Correct balances and actionable validation |
| M04 | Timezone change and historical date | Accurate device-local time and stored offset |
| M05 | All payment methods and blank | Values survive app restart |
| M06 | Receipt PDF, Save As, cancel, reopen and inspect | Actual valid file, correct names/amounts/pages, cancel safe |
| M07 | Visual PDF, compact sheet, multiple pages, Unicode and long names | Readable page layout, matching totals, no clipping |
| M08 | Backup restore / malformed file / deletion confirmation | Valid restore, invalid data rejected, no accidental loss |
| M09 | No network permissions; airplane mode | All offline features work |
| M10 | Upgrade previous version signed with compatible signing key | Existing data preserved; verify backup recovery |
| M11 | Play-generated APK on internal track | Install and run through all above flows |
| M12 | Screen rotation, font scaling and navigation | UI usable and no data loss |
| M13 | Privacy and developer information | Accessible from app; external policy opens on hosted HTTPS URL |
| M14 | Concurrent export attempts, picker cancellation, limited storage | No crash; clear success/failure feedback |
| M15 | Restore backup after uninstall | Records restored from previously exported backup |

Automated PDF tests use mock canvas rendering and a blank synthetic JPEG fixture; they check logic, drawing commands, pagination and bridge invocation, not visual fidelity or the Android save picker.

## v1.9
- Dropdown closed by default; open shows 120 options; Thai search returns THB; no-match search empty; selection closes panel and updates currency.
- Back closes dropdown, then form, then prompts at home; cancel retains app; confirm invokes native exit.
- Light/Dark/System preference persists. Manual: check contrast, system theme, Android 16 back gesture and PDF exports.

## Final build manual additions

- Test baked 3D frames, motion/still fallback, older WebView message, soft keyboard resizing, high font scaling and low-memory startup.
- Simulate a WebView renderer exit; check data retained and page reopens; ensure crash details appear locally and sharing happens only by explicit user choice.
- Test high-resolution camera photos, multi-selection, HEIC, picker cancellation, evidence PDFs, backup and old data migration on real Android devices.
