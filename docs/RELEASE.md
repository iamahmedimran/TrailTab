# TrailTab v1.12 — Final 3D release candidate

## Update the repository using GitHub Desktop
Extract the repository ZIP to a temporary folder. Open your existing TrailTab repository in GitHub Desktop. Copy the extracted source files into its root (including hidden .github and .gitignore), replacing matching files; never delete the repository's .git directory or unrelated files.

Commit summary:
```text
Release v1.12: final 3D animations, crash recovery and Play code 14
```
Commit and Push origin. Check Actions for CI results.

## Create the GitHub version release
Open https://github.com/iamahmedimran/TrailTab/releases/new
- Tag: v1.12.0 (only if unused).
- Target: updated main commit.
- Title: TrailTab v1.12 — Final 3D Release Candidate
- Paste RELEASE_V1.12.md into the description.
- Upload the individual test APK, developer unsigned AAB (clearly labeled), release notes and SHA256SUMS.txt from the release package if desired.
- Keep as a pre-release until real-device testing and official Bundletool validation are satisfactory.

## Update Google Play
Keep the same package and registered upload key. Proposed code 14 is higher than previously prepared code 13; confirm that 14 is unused in App Bundle Explorer. If not, increment the version code in release_config.py and rebuild.
```bash
python build_bundle.py --unsigned dist/TrailTab_v1.12_Code14_UNSIGNED.aab
```
Use the Play update package's signing and validation instructions. Never upload the test APK or its certificate in place of the existing upload key. Keep the same closed testing track, testers and countries; create/replace the release draft and upload the signed AAB. Do not stop the test to update its bundle.

## Store listing and privacy
See docs/store/PLAY_STORE_UPDATE.md for exact navigation. Deploy the updated docs directory through GitHub Pages (main / docs), and verify the live HTTPS privacy URL. Review data safety and policies against the actual delivered app, particularly local optional crash diagnostics and user-chosen receipt photos. Capture real screenshots of the current application. See TEST_RESULTS.md for local checks and pending tests.
