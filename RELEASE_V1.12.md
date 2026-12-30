# TrailTab v1.12 — Final 3D Release Candidate

**Version name:** 1.12 · **Version code:** 14 · **GitHub tag:** `v1.12.0`  
**Package:** `com.trailtab.app` · **Minimum SDK:** 24 (Android 7.0) · **Target SDK:** 36

## What's new
- Detailed, animated travel scenes rendered in advance and played as bundled WebP frames on 2D canvases. No runtime WebGL rendering in the Android app; improved compatibility with graphics drivers. Still-frame or flat fallback when needed.
- Low-memory startup and recovery after WebView process exits or unexpected closure. Optional locally stored crash diagnostics; nothing is transmitted automatically.
- Improved compatibility with older WebViews, large font settings and soft keyboard behavior.
- Separate receipt camera/gallery actions, high-resolution photo resizing, up to four photos per expense, HEIC handling and gallery multi-selection.
- Photo viewer, evidence pages in the Detailed Expenses PDF and photo-inclusive backup/restore.
- Refreshed Light/Dark interface, offline fonts/icons, quick settlement workflows and improved date/time presentation.
- All existing trip expense tracking, 120 currencies, custom/equal/percentage splits, insights and three PDF reports retained.

## Release status
This is the final source supplied by the developer, packaged as a **release candidate**. The test APK is signed with a new development certificate. The unsigned AAB requires official Bundletool validation and the existing registered Google Play upload key. Normal production review and full device testing remain separate. Backup data before replacing any differently signed sideloaded APK.

Minimum SDK was set to 24 to preserve the previous Play Console automatic-protection configuration; source compatibility improvements for older Android versions do not change the Play build's minimum API.

See [release procedure](docs/RELEASE.md), [store update checklist](docs/store/PLAY_STORE_UPDATE.md), and [verification](docs/TEST_RESULTS.md).
