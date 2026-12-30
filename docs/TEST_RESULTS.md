# TrailTab v1.12 final-candidate verification — 30 December 2026

## Completed locally
- The uploaded final APK's index.html, classes.dex and logo matched the uploaded final source byte for byte before the release metadata changes.
- Independently verified the supplied APK's v2 signature, content digest, DEX checksum and archive integrity.
- All eight JavaScript regression suites passed after the display-version and privacy-text changes. These include expenses, settlements, currency precision, reports, date/time, percentages, appearance and Android-back logic.
- Native-shell simulation passed against mocked Android APIs (simulated API 21, 23, 30, 33 and 36), covering gallery multi-select, high-resolution and HEIC photos, camera, missing apps, page crash recovery, crash report, calm start, low memory, missing WebView, backup picker and Save As. Compiled the test Java against local stand-ins using the Java compiler module with source and target level 8.
- Rebuilt the test APK and unsigned AAB with package com.trailtab.app, version 1.12, code 14, minSdk 24, targetSdk 36. Manifest parser verified launcher, windowSoftInputMode, non-exported photo provider, temporary URI grants and absence of requested permissions. Both binary payloads match the updated source assets and DEX.
- Final test APK: v2 RSA signature, signed-content digest, DEX checksums and ZIP integrity passed. V2 only is sufficient for the configured SDK 24+; original source retains legacy v1 signing for older minimum SDKs.
- Created a temporary development-signed AAB and Java jarsigner verified its JAR signature. This development-signed AAB is not distributed or suitable for Play upload.
- Native CrashLog Java source and its one equal-length DEX version string were updated from 1.10 to 1.12; DEX ordering, size, SHA-1 signature and Adler-32 checksum were checked after the exact string patch. Source hash stamp updated. No functional native code replacement or full Android SDK recompilation performed, since the new source came with a matching precompiled DEX.
- Updated the web and in-app privacy text for the existing crash-diagnostic sharing feature. Web copies remain identical.

## Pending
- Full browser/WebView graphics testing (local Chromium executable unavailable; CI configured to run browser suites).
- Official Bundletool and Android SDK apksigner: not available in this execution environment. Use the supplied validation commands and CI before uploading.
- Physical Android device/emulator update test, Play-generated APK installation, screenshots and Play review.
- Signing with the developer's existing registered upload key.

The final source is packaged as a release candidate, not a claim of Google Play approval.
