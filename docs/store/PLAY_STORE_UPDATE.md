# Updating the existing TrailTab Google Play listing

## A. Open the store listing
1. Sign into https://play.google.com/console and select the existing TrailTab app.
2. Grow users > Store presence > Store listings (or Main store listing), then open the Main store listing for English (United States).
3. Edit the app name (up to 30 characters), short description (up to 80) and full description (up to 4,000). Use Store_Listing.txt as a suggested draft; keep the existing app name unless you want to change it.
4. Scroll to Graphics. Keep or replace the 512 x 512 PNG icon and 1024 x 500 feature graphic as needed.
5. Under Phone screenshots, remove outdated images, upload fresh ones from this build, and rearrange them. Use 2–8 images, JPEG or PNG, each side 320–3840 px, max 8 MB each. A clean 1080 x 1920 portrait (9:16) is a good option. Do not stretch or crop away the actual UI.
6. For each image add accessible alt text if prompted, and accurately complete the AI asset declaration if required. Capture genuine current screenshots rather than using AI-generated mockups.
7. Save the Main store listing and repeat for other language/custom listings if applicable.

## B. Suggested screenshot order (capture on your installed final app)
1. Home — animated travel island and main navigation.
2. Trip overview — a sample trip and expense cards.
3. Add expense — payer, category, date and split fields.
4. Receipt photos — sample receipt or mock non-private photo attachment.
5. Balances — suggested settlements and member balances.
6. Insights — spending charts.
7. Export — three PDF report options.
8. Settings or dark/light view — optional.

Use sample names, trip records, receipts and amounts. Avoid real personal/contact information, sensitive data, or unrelated photos. Don't pretend a desktop web preview is an Android screenshot. On Android, use Power + Volume Down or the device screenshot shortcut. Transfer the PNG/JPEG screenshots to your computer. Android device/emulator captures are not included in this package.

## C. Other details
- Grow users > Store presence > Store settings: review existing app category, tags, support email, optional phone/website and external marketing setting. Finance is the current category; verify it is still the best fit.
- Monitor and improve > Policy and programs > App content: update privacy policy URL and Data safety/app content declarations as needed. Final build introduces optional user-directed crash diagnostics. No data is automatically sent by TrailTab; review any sharing flow, SDKs and Play protection features before declaring.
- The updated privacy HTML is at docs/privacy.html; deploy main/docs and verify https://iamahmedimran.github.io/TrailTab/privacy.html.
- Keep the same package ID, tester list, and track.

## D. Submit
After saving all changes, open Publishing overview. Select Send changes for review when prompted. If managed publishing is enabled, after approval select Publish changes when ready; otherwise approved changes generally publish automatically. Upload the signed version-code-14 AAB separately through the same closed testing track, and coordinate listing publication with rollout so the screenshots show the version users receive. Do not delete the app or remove existing testers just to refresh listing assets.

Official references:
- https://support.google.com/googleplay/android-developer/answer/9866151
- https://support.google.com/googleplay/android-developer/answer/9859152
- https://support.google.com/googleplay/android-developer/answer/9859654
