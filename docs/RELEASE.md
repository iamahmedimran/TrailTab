# Release and GitHub publishing guide

## Upload the repository

1. Extract the ZIP. Create a new GitHub repository named `trailtab` (private recommended until you choose a license and complete review). Do not initialize it with another README.
2. Upload all extracted files, retaining directories and hidden files such as `.github` and `.gitignore`. Using Git is recommended:

```bash
git init
git add .
git commit -m "Initial TrailTab 1.7 source release"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/trailtab.git
git push -u origin main
```

3. Check the Actions tab. For public privacy hosting, enable GitHub Pages from main /docs if supported by the repository's plan. The default URL will be determined by your GitHub account/repository name.

## Signing and release builds

Never commit private signing files, passwords or any personal trip records. A public DER certificate is included in docs/store/ to identify the prior upload signer, not to sign anything.

Set the following environment variables to **your existing** PEM files outside the repository:

```bash
export TRAILTAB_SIGNING_KEY=/secure/path/signing-key.pem
export TRAILTAB_SIGNING_CERT=/secure/path/signing-cert.pem
python build_bundle.py dist/TrailTab_v1.7.aab
```

The scripts verify that the private key matches the certificate. Compare the certificate fingerprint to the registered upload certificate in the Play Console. Do not substitute the development key. On a first Play submission, complete Play App Signing as directed by Google. Upload key and app signing key may differ; signatures must match for in-place upgrades to earlier sideloaded builds.

```bash
openssl x509 -inform DER -in docs/store/TrailTab_upload_certificate.der -noout -fingerprint -sha256
openssl x509 -in "$TRAILTAB_SIGNING_CERT" -noout -fingerprint -sha256
```

## Release gates

- [ ] Run all automated and manual tests; review docs/TEST_CASES.md.
- [ ] Validate the AAB with official bundletool (not included), e.g. `java -jar bundletool.jar validate --bundle=dist/TrailTab_v1.7.aab`.
- [ ] Use official Android SDK tools to verify APKs and install/test on real devices.
- [ ] Complete Play internal testing and inspect generated APKs.
- [ ] Confirm target SDK and all applicable policy requirements in Play Console.
- [ ] Publish privacy policy over HTTPS; verify it matches app behavior.
- [ ] Capture genuine installed-app screenshots and use the supplied listing artwork.
- [ ] Confirm support contact, content rating, audience, data safety, no-ads and financial-features declarations.
- [ ] Complete required account-specific closed testing before production if applicable.
- [ ] Create a GitHub Release with signed artifacts only after validation. Never attach the private key.

Store assets and draft text are in docs/store/. CI artifacts are development-signed and not intended for release.

## Versioning

Increment the version code and version name consistently in build.py and build_bundle.py (including the binary manifest string table); update store copy and documentation. Keep package ID unchanged for updates. Avoid rolling out untested native changes. The custom CLI builders reproduce the existing app packaging approach rather than relying on Gradle; they do not replace official Play validation.
