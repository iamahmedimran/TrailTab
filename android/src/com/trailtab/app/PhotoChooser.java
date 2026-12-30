package com.trailtab.app;

import android.net.Uri;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebView;

/** Sends the page's file inputs to MainActivity. */
class PhotoChooser extends WebChromeClient {
    private final MainActivity activity;

    PhotoChooser(MainActivity activity) { this.activity = activity; }

    @Override public boolean onShowFileChooser(WebView view, ValueCallback<Uri[]> callback, FileChooserParams params) {
        activity.choose(callback, params);
        return true;
    }
}
