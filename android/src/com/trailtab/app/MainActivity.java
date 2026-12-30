package com.trailtab.app;

import android.app.Activity;
import android.app.ActivityManager;
import android.content.ActivityNotFoundException;
import android.content.ClipData;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.graphics.Matrix;
import android.media.ExifInterface;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.util.Base64;
import android.view.Gravity;
import android.view.View;
import android.view.Window;
import android.webkit.JavascriptInterface;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.widget.Button;
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import android.widget.TextView;
import android.widget.Toast;
import java.io.File;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.io.OutputStream;
import java.util.LinkedHashSet;

/** Shows the bundled page in a WebView and gives it Android's camera, gallery and Save As screens. */
public class MainActivity extends Activity {
    static final int SAVE = 7001, PICK = 7002, CAMERA = 7003;
    static final int MAX_PHOTOS = 4, PHOTO_SIDE = 1600; // same limits as PHOTO_MAX and PHOTO_SIDE in the page

    private FrameLayout frame;
    private WebView webView;
    private byte[] pendingFile;
    private ValueCallback<Uri[]> photoCallback;
    private File capture;
    private boolean photoRequest;
    private long lastGone;
    private boolean still;
    private long shownAt;

    @Override protected void onCreate(Bundle state) {
        super.onCreate(state);
        CrashLog.install(getApplicationContext());
        requestWindowFeature(Window.FEATURE_NO_TITLE);
        getWindow().setStatusBarColor(0xff2b6a60);
        getWindow().setNavigationBarColor(0xff023c3d);
        PhotoProvider.clear(this);
        frame = new FrameLayout(this);
        frame.setBackgroundColor(0xff023c3d);
        frame.setFitsSystemWindows(true);
        setContentView(frame);
        still = lowMemory() | diedLastTime();
        showPage();
        CrashLog.offer(this);
    }

    /** Android Go and similar phones: show the scenes as single pictures. */
    private boolean lowMemory() { return ((ActivityManager) getSystemService(Context.ACTIVITY_SERVICE)).isLowRamDevice(); }

    /**
     * "running" stays set only if the app vanished while on screen. One such end gives a calm start without motion next time;
     * two ends without a good session in between make that permanent until the app is updated.
     */
    private boolean diedLastTime() {
        SharedPreferences p = CrashLog.prefs(this);
        long installed = 0;
        try { installed = getPackageManager().getPackageInfo(getPackageName(), 0).lastUpdateTime; } catch (Exception e) { /* keep 0 */ }
        boolean updated = p.getLong("installed", -1) != installed; // installing an update also ends a running app
        boolean died = !updated && p.getBoolean("running", false);
        int ends = updated ? 0 : p.getInt("ends", 0) + (died ? 1 : 0);
        p.edit().putLong("installed", installed).putInt("ends", ends).putBoolean("running", false).commit();
        return died || ends >= 2;
    }

    @Override protected void onStart() {
        super.onStart();
        shownAt = System.currentTimeMillis();
        CrashLog.prefs(this).edit().putBoolean("running", true).commit();
    }

    /** Leaving the app normally is not a crash. */
    @Override protected void onStop() {
        super.onStop();
        SharedPreferences.Editor e = CrashLog.prefs(this).edit().putBoolean("running", false);
        if (!still && System.currentTimeMillis() - shownAt > 20000) e.putInt("ends", 0);
        e.commit();
    }

    private void showPage() {
        try {
            webView = new WebView(this);
            webView.setWebViewClient(new PageClient(this));
            webView.setWebChromeClient(new PhotoChooser(this));
            WebSettings s = webView.getSettings();
            s.setJavaScriptEnabled(true);
            s.setDomStorageEnabled(true);
            s.setBlockNetworkLoads(true);
            s.setAllowFileAccess(false);
            s.setAllowContentAccess(false);
            s.setAllowFileAccessFromFileURLs(false);
            s.setAllowUniversalAccessFromFileURLs(false);
            s.setTextZoom(Math.min(s.getTextZoom(), 130)); // larger system text still helps, without breaking the layout
            frame.addView(webView);
            webView.addJavascriptInterface(this, "TrailTabNative");
            webView.loadUrl("file:///android_asset/index.html" + (still ? "#still" : ""));
        } catch (Throwable e) { // WebView is switched off, missing or being updated right now
            webView = null;
            showProblem();
        }
    }

    /** Plain Android screen for a phone whose WebView cannot run; the saved trips are not touched. */
    private void showProblem() {
        LinearLayout box = new LinearLayout(this);
        box.setOrientation(LinearLayout.VERTICAL);
        box.setGravity(Gravity.CENTER);
        box.setPadding(60, 60, 60, 60);
        TextView text = new TextView(this);
        text.setText("TrailTab needs Android System WebView.\n\nPlease update or enable it (and Google Chrome) in the Play Store, then open TrailTab again. Your saved trips are safe.\n");
        text.setTextColor(0xffffffff);
        text.setTextSize(17);
        text.setGravity(Gravity.CENTER);
        Button store = new Button(this);
        store.setText("Open Play Store");
        store.setOnClickListener(new View.OnClickListener() { @Override public void onClick(View v) { updateWebView(); } });
        box.addView(text);
        box.addView(store);
        frame.removeAllViews();
        frame.addView(box);
    }

    @JavascriptInterface public void updateWebView() {
        runOnUiThread(new Runnable() { @Override public void run() {
            try { startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse("market://details?id=com.google.android.webview"))); }
            catch (ActivityNotFoundException e) { toast("Please update Android System WebView from your app store."); }
        }});
    }

    /** The page's process ended. Saved trips are on disk, so open a fresh page instead of letting Android close the app. */
    void pageGone(WebView view, boolean crashed) {
        if (view != webView) return;
        if (crashed) CrashLog.note(this, "The page process crashed.");
        photoCallback = null; // it belonged to the page that is gone
        capture = null;
        frame.removeView(webView);
        webView.destroy();
        long now = System.currentTimeMillis();
        if (now - lastGone < 8000) { webView = null; showProblem(); return; } // reloading does not help: do not loop
        lastGone = now;
        still = true;
        showPage();
        toast("The page was reloaded. Your saved trips are safe.");
    }

    @Override public void onBackPressed() { if (webView == null) finish(); else webView.evaluateJavascript("androidBack()", null); }

    @JavascriptInterface public void exitApp() { runOnUiThread(new Runnable() { @Override public void run() { finish(); } }); }

    @JavascriptInterface public void saveReceipt(String name, String base64) { saveFile(name, base64, "application/pdf"); }

    @JavascriptInterface public void saveFile(String name, String base64, String mime) {
        pendingFile = Base64.decode(base64, Base64.DEFAULT);
        final Intent i = new Intent(Intent.ACTION_CREATE_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType(mime).putExtra(Intent.EXTRA_TITLE, name);
        runOnUiThread(new Runnable() { @Override public void run() { if (!open(i, SAVE)) { pendingFile = null; toast("No file manager was found to save with."); } } });
    }

    /** Opens the camera, the gallery or a general file picker for a file input on the page. */
    void choose(ValueCallback<Uri[]> callback, WebChromeClient.FileChooserParams params) {
        if (photoCallback != null) photoCallback.onReceiveValue(null);
        photoCallback = callback;
        String[] accept = params.getAcceptTypes();
        boolean image = accept != null && accept.length > 0 && accept[0] != null && accept[0].startsWith("image/");
        photoRequest = image;
        boolean many = params.getMode() == WebChromeClient.FileChooserParams.MODE_OPEN_MULTIPLE;
        if (image && params.isCaptureEnabled()) {
            capture = PhotoProvider.newFile(this);
            Uri target = PhotoProvider.uri(capture);
            Intent i = new Intent("android.media.action.IMAGE_CAPTURE").putExtra("output", target);
            i.setClipData(ClipData.newRawUri("", target));
            i.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION | Intent.FLAG_GRANT_WRITE_URI_PERMISSION);
            if (!open(i, CAMERA)) fail("No camera app was found.");
            return;
        }
        if (!image) {
            if (!open(params.createIntent(), PICK)) fail("No file picker was found.");
            return;
        }
        if (Build.VERSION.SDK_INT >= 33) { // Android's own photo picker: shows the gallery, needs no permission
            Intent i = new Intent("android.provider.action.PICK_IMAGES").setType("image/*");
            if (many) i.putExtra("android.provider.extra.PICK_IMAGES_MAX", MAX_PHOTOS);
            if (open(i, PICK)) return;
        }
        Intent i = new Intent(Intent.ACTION_GET_CONTENT).addCategory(Intent.CATEGORY_OPENABLE).setType("image/*")
            .putExtra(Intent.EXTRA_ALLOW_MULTIPLE, many);
        if (!open(i, PICK)) fail("No gallery app was found.");
    }

    private boolean open(Intent i, int request) {
        try { startActivityForResult(i, request); return true; }
        catch (ActivityNotFoundException e) { return false; }
        catch (SecurityException e) { return false; }
    }

    private void fail(String message) { deliver(null); toast(message); }

    private void toast(String message) { Toast.makeText(this, message, Toast.LENGTH_SHORT).show(); }

    /** Answers the page's file input exactly once; null means nothing was chosen. */
    private void deliver(Uri[] uris) {
        ValueCallback<Uri[]> c = photoCallback;
        photoCallback = null;
        if (c != null) c.onReceiveValue(uris);
    }

    @Override protected void onActivityResult(int request, int result, Intent data) {
        super.onActivityResult(request, result, data);
        if (request == SAVE) save(result, data);
        else if (request == PICK) prepare(result == RESULT_OK ? picked(data) : null);
        else if (request == CAMERA) prepare(result == RESULT_OK ? captured(data) : null);
    }

    /** Several photos arrive in ClipData and a single one in getData(); FileChooserParams.parseResult reads only the latter. */
    static Uri[] picked(Intent data) {
        if (data == null) return null;
        LinkedHashSet<Uri> all = new LinkedHashSet<Uri>();
        ClipData clip = data.getClipData();
        for (int i = 0; clip != null && i < clip.getItemCount(); i++) if (clip.getItemAt(i).getUri() != null) all.add(clip.getItemAt(i).getUri());
        if (data.getData() != null) all.add(data.getData());
        return all.isEmpty() ? null : all.toArray(new Uri[0]);
    }

    /** The camera normally fills our file; a few camera apps only hand back a small bitmap. */
    private Uri[] captured(Intent data) {
        File f = capture;
        capture = null;
        if (f == null) return null;
        if (f.length() == 0) {
            Object small = data == null || data.getExtras() == null ? null : data.getExtras().get("data");
            if (!(small instanceof Bitmap) || !write((Bitmap) small, f)) { toast("The camera did not return a photo. Please try again."); return null; }
        }
        return new Uri[] {PhotoProvider.uri(f)};
    }

    /** Large photos and HEIC, which WebView cannot open, become ordinary JPEGs of a sensible size, away from the main thread. */
    private void prepare(final Uri[] uris) {
        if (uris == null || !photoRequest) { deliver(uris); return; }
        final ValueCallback<Uri[]> mine = photoCallback;
        new Thread(new Runnable() { @Override public void run() {
            for (int i = 0; i < uris.length; i++) uris[i] = toJpeg(uris[i]);
            runOnUiThread(new Runnable() { @Override public void run() { if (mine == photoCallback) deliver(uris); } });
        }}).start();
    }

    private boolean isHeic(Uri u) {
        try { String t = getContentResolver().getType(u); return t != null && (t.startsWith("image/heic") || t.startsWith("image/heif")); }
        catch (RuntimeException e) { return false; }
    }

    private Uri toJpeg(Uri source) {
        File copy = null;
        try {
            copy = PhotoProvider.newFile(this);
            copy(source, copy);
            BitmapFactory.Options o = new BitmapFactory.Options();
            o.inJustDecodeBounds = true;
            BitmapFactory.decodeFile(copy.getPath(), o);
            boolean heic = isHeic(source);
            int side = Math.max(o.outWidth, o.outHeight);
            if (side <= 0 || !heic && side <= 2 * PHOTO_SIDE) return source; // unreadable here, or already small enough for the page
            o.inJustDecodeBounds = false;
            o.inSampleSize = 1;
            while (side / (o.inSampleSize * 2) >= PHOTO_SIDE) o.inSampleSize *= 2;
            Bitmap b = BitmapFactory.decodeFile(copy.getPath(), o);
            if (b == null) return source;
            if (!heic) b = upright(b, copy); // Android already turns HEIC pictures the right way up
            File f = PhotoProvider.newFile(this);
            return write(b, f) ? PhotoProvider.uri(f) : source;
        } catch (Exception e) { return source; }
        catch (OutOfMemoryError e) { return source; }
        finally { if (copy != null) copy.delete(); }
    }

    /** JPEGs store the phone's rotation as a tag, which is lost when the picture is written again. */
    private static Bitmap upright(Bitmap b, File f) throws java.io.IOException {
        int tag = new ExifInterface(f.getPath()).getAttributeInt(ExifInterface.TAG_ORIENTATION, 1), turn = tag == 6 ? 90 : tag == 3 ? 180 : tag == 8 ? 270 : 0;
        if (turn == 0) return b;
        Matrix m = new Matrix();
        m.postRotate(turn);
        return Bitmap.createBitmap(b, 0, 0, b.getWidth(), b.getHeight(), m, true);
    }

    private void copy(Uri source, File target) throws java.io.IOException {
        InputStream in = getContentResolver().openInputStream(source);
        if (in == null) throw new java.io.IOException("No data");
        try {
            FileOutputStream out = new FileOutputStream(target);
            try { byte[] part = new byte[65536]; for (int n; (n = in.read(part)) > 0; ) out.write(part, 0, n); } finally { out.close(); }
        } finally { in.close(); }
    }

    private static boolean write(Bitmap b, File f) {
        try {
            FileOutputStream out = new FileOutputStream(f);
            try { return b.compress(Bitmap.CompressFormat.JPEG, 90, out); } finally { out.close(); }
        } catch (java.io.IOException e) { return false; }
    }

    private void save(int result, Intent data) {
        byte[] bytes = pendingFile;
        pendingFile = null;
        if (result != RESULT_OK || data == null || data.getData() == null || bytes == null) return;
        try {
            OutputStream out = getContentResolver().openOutputStream(data.getData());
            try { out.write(bytes); } finally { out.close(); }
            toast("File saved");
        } catch (Exception e) { toast("Unable to save file. Please try again."); }
    }
}
