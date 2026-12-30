<p align="center">
  <img src="assets/logo.png" alt="TrailTab logo" width="112">
</p>

<h1 align="center">TrailTab</h1>
<p align="center"><strong>Travel together. Track expenses. Settle fairly.</strong></p>
<p align="center">Android · Offline-first · Version 1.12 · JavaScript + Python</p>

TrailTab is an offline group travel expense tracker. Organize trips, add companions, record who paid, share costs fairly and produce PDF records without an account.

## Features

| Trips & spending | Balances & reporting |
|---|---|
| Multiple trips, travel companions and budgets | Equal, custom or percentage expense splits |
| 120 currency choices, with appropriate minor units | Member balances and suggested settlements |
| Payer selection and filtering | Category, member and time-based insights |
| Automatic local payment date/time, with manual entry | Detailed Expenses, Overall Balance Sheet and Advanced Visual Analytics PDFs |
| Optional cash, card or bank transfer | Local backup and restore, including photos |
| Cash memo / receipt photos as evidence | 3D travel scenes and motion |

TrailTab records expenses and settlements; it does **not** transfer money, exchange currencies, synchronize across devices or connect to financial accounts. Each trip uses one selected currency.

## Try locally

The HTML interface is self-contained and uses browser local storage. For development, open `assets/index.html` directly in a modern browser, or start a local server:

```bash
python -m http.server 8000
```

Open http://localhost:8000/assets/index.html. Choose “Explore with a sample trip” to see the features. Browser data is separate from Android app data.

## Android build

| Item | Value |
|---|---|
| Application ID | `com.trailtab.app` |
| Version name / code | 1.12 / 14 |
| Minimum API | 24 (Android 7.0), with Android System WebView 78 or newer |
| Target API | 36 |
| Android shell | Native Activity/WebView (Java in `android/src`, compiled copy included) |
| Runtime dependencies | Android framework, bundled assets; no external services |

### Requirements

Python 3.10+, Node.js 18+, OpenSSL, and JDK 17+ with the JAR signing module. Python 3.12, Node 22 and JDK 21 are selected in CI. The custom build scripts do not require Android Studio or Gradle. For a production release, additionally use Android SDK tools and official bundletool for validation.

### Local development build

```bash
python -m pip install -r requirements-dev.txt
python scripts/create_dev_key.py
python build.py dist/TrailTab-dev.apk
python tests/verify_apk.py dist/TrailTab-dev.apk
python build_bundle.py dist/TrailTab-dev.aab
```

The local signing key is generated only when explicitly requested and is ignored by Git. These are **development builds**, not update-compatible with the original release signature.

### Test

```bash
python scripts/run_tests.py
python -m playwright install chromium
python scripts/run_tests.py --browser
python tests/test_native_shell.py   # needs a JDK
```

After editing `android/src`, run `python scripts/build_dex.py` to recompile `android/classes.dex`; the build stops with a reminder if you forget.

The eight JavaScript suites run independently in Node's VM with synthetic fixtures and mocked UI. The optional browser suite uses Playwright and a mobile viewport; the tests fix timezone to Asia/Dhaka. See [test cases](docs/TEST_CASES.md) and [verification results](docs/TEST_RESULTS.md). GitHub Actions runs tests and creates test-signed artifacts on the Ubuntu runner.

## Project structure

```text
assets/                    App interface, logo and original vector logo
  index.html               UI, local data, balances, analytics and PDF generator
android/                   Android shell: Java source and its compiled classes.dex
build.py                   Android resources, APK construction/signing
build_bundle.py            Android App Bundle construction and optional JAR signing
release_config.py          Shared Android package/version/SDK configuration
tools/scene3d/             Renders the 3D scenes into picture frames (not part of the app)
scripts/                   Test runner and development key generator
tests/                     Unit, regression, browser and APK verification tests
docs/                      Architecture, test plan, release and privacy documentation
docs/store/                Store listing, icon, feature graphic, public certificate
.github/                   CI workflow and issue templates
```

## Release and Play Store

Read [release instructions](docs/RELEASE.md) before signing. For Google Play use your **existing registered upload key**, verifying its SHA-256 fingerprint in Play Console. The included DER file is a historical public certificate, not proof of the registered upload key. The custom AAB needs official bundletool and device/Play Console validation before submission. No signing secrets are provided.

The repo includes a privacy-policy web page at `docs/privacy.html` and a web copy of the app at `docs/index.html` (keep it identical to `assets/index.html`). To publish it via GitHub Pages, choose main / `docs` as the publishing source in repository Settings → Pages. Verify the public HTTPS URL before adding it to your Play listing.

## Developer

**Ahmed Imran Kabir**  
Assistant Professor, United International University, Bangladesh  
Email: [ahmedimran@bus.uiu.ac.bd](mailto:ahmedimran@bus.uiu.ac.bd)  
Phone: +880 1680 085443

[Privacy policy](https://iamahmedimran.github.io/TrailTab/privacy.html) · [Security](SECURITY.md) · [Changelog](CHANGELOG.md) · [Contribution guidelines](CONTRIBUTING.md)

## Rights

See [LICENSE](LICENSE). This repository does not grant an open-source license by default. The developer may choose a license before making the repository public.

## v1.12 — Final build candidate
Pre-rendered 3D travel scenes (no live WebGL in the app), improved fallback and low-memory startup, WebView crash recovery, optional local crash reports, receipt photos, photo-inclusive backups, and offline expense reporting. See [release notes](RELEASE_V1.12.md).

Play update uses proposed version code 14, minSdk 24 and targetSdk 36. To build an unsigned Play candidate: `python build_bundle.py --unsigned dist/TrailTab_v1.12_Code14_UNSIGNED.aab`. Validate and sign with your registered upload key. Development keys are for sideload testing only.

V1.9 appearance revision: two choices (Light, Dark); embedded offline developer portrait.
