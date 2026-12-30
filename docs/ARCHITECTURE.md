# Architecture and data model

## Layers

1. **Native shell** — the Java code in `android/src` (compiled copy: `android/classes.dex`) creates an Activity and embedded WebView; enables JavaScript and DOM storage, blocks network loads and disables ordinary file/content access. It loads the bundled HTML using the Android asset URL. PhotoChooser (WebChromeClient) passes the page's file inputs to the Activity, which opens the camera, the gallery (Android's photo picker from Android 13) or, for backups, the general file picker. The camera writes to the private cache through PhotoProvider, which is not exported and grants access to one photo at a time, so no camera or storage permission is needed. HEIC photos and photos over 3200 px are converted to smaller JPEGs. PageClient reopens the page if its process ends. On phones with very little memory, after an unexpected close, or after a page crash, the page opens as `index.html#still`, which shows the 3D scenes as single pictures. If WebView is missing or too old, a short message explains how to update it. The page's script is kept to ES2018 so that older WebViews can read it. CrashLog stores the last crash locally and offers to share it.
2. **Presentation and application logic** — assets/index.html contains responsive UI, trip and expense forms, filters, balances, charts, backup validation and exports.
3. **Persistence** — a JSON model in WebView localStorage. No backend, sign-in, advertising, tracking SDKs or network permissions are declared. Clearing app data or uninstalling may remove records; export backups before doing so. Cash memo photos are resized (longest side 1600 px, JPEG) and kept in IndexedDB (`trailtab-photos`); an expense stores only photo ids. The backup file embeds the photos; the text backup does not.
4. **PDF export** — canvas-based report pages are encoded as JPEG images and assembled into a PDF, then passed to the native bridge. The Activity uses Android's document picker to write to a user-selected destination. Browser mode uses its download mechanism. Reports are raster-based, not searchable text PDFs.
5. **3D scenes** — the detailed models are rendered on a computer by `tools/scene3d/bake.py` (models in `models.js`, WebGL2 renderer in `engine.js`) and stored at the end of `index.html` as WebP frames. The app only plays these pictures on 2D canvases, blending each frame into the next, and keeps about a dozen decoded frames per scene. It uses no WebGL: starting it crashed the graphics driver, and so the whole app, on a Galaxy S24 Ultra with Android 17. If pictures cannot be decoded, the flat-shaded scenes (`SCENES`) and plain icons are used.

## Core entities

| Entity | Important fields |
|---|---|
| Trip | id, name, currency, budget, people, expenses, settlements |
| Person | id, name |
| Expense | title, amount, payer, category, split method, shares, date, time, UTC offset, payment method, photos (ids, max. 4) |
| Settlement | from, to, amount, date/time, UTC offset, optional payment method, optional expenseId (settled together with that expense) |

Amounts are integer minor units according to a currency's precision; a trip cannot mix currencies. Equal splits distribute the remainder deterministically. Custom splits must sum to the expense. A member balance equals amount paid minus allocated share plus settlements sent minus settlements received. Balance sum must be zero. Settlements are excluded from spending totals to avoid double counting.

## Trust boundaries

The WebView loads local assets and has no network permission. Exported PDFs and backups leave the private app context only by user action. The save bridge is intended only for locally bundled content. The app does not implement device-wide encryption, multi-device synchronization or authentication. The bespoke native wrapper is generated, not a conventional Gradle project; Android device and official toolchain validation are required before release.
