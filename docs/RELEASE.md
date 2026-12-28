# GitHub publishing procedure — TrailTab v1.10 Beta 2

## 1. Update existing repository
Extract TrailTab_GitHub_Source_Final.zip. Do not upload the ZIP itself to the source tree.
Recommended on Windows with Git installed: clone your existing repository, copy the extracted files into the clone (including hidden .github and .gitignore), then run:

```powershell
git clone https://github.com/iamahmedimran/TrailTab.git
cd TrailTab
# Copy extracted source files here before running the following commands.
git status
git add -A
git diff --cached --stat
git commit -m "Finalize v1.10 beta 2 report selector and analytics"
git push origin main
```

Alternatively upload extracted files at https://github.com/iamahmedimran/TrailTab/upload/main preserving paths; Git is safer for hidden files. Do not delete unrelated existing files. Check Actions for CI results.

## 2. Create release
Open https://github.com/iamahmedimran/TrailTab/releases/new
- Tag: v1.10.0-beta.2 (if already published, use a new unused tag such as v1.10.0-beta.3; do not silently overwrite).
- Target: main, after source commit.
- Title: TrailTab v1.10 Beta 2 — Advanced Reports
- Paste RELEASE_NOTES.md into description.
- Attach APK, AAB and SHA256SUMS.txt individually from release-assets.
- Check Set as a pre-release. Save draft until device testing is complete, then publish.

## 3. Privacy policy
If not already enabled, Settings > Pages > Deploy from a branch > main > /docs > Save.
Expected URL: https://iamahmedimran.github.io/TrailTab/ (verify after deployment).

## 4. Validation
Back up trips before installing. Different signing certificates prevent in-place updates. Test all three PDF reports, 8 px spacing in both themes, companion removal and backup/restore. Validate AAB with official bundletool before Play submission. Never upload private signing keys. The version code is unchanged (11); a later Play upload may require a higher code.
