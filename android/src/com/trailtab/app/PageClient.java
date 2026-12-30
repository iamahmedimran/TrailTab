package com.trailtab.app;

import android.webkit.RenderProcessGoneDetail;
import android.webkit.WebView;
import android.webkit.WebViewClient;

/** Without this, Android closes the whole app when the WebView's page process crashes or is removed to free memory. */
class PageClient extends WebViewClient {
    private final MainActivity activity;

    PageClient(MainActivity activity) { this.activity = activity; }

    // Called on Android 8 and later. No @Override: the method is newer than the android-23 jar.
    public boolean onRenderProcessGone(WebView view, RenderProcessGoneDetail detail) {
        activity.pageGone(view, detail != null && detail.didCrash());
        return true;
    }
}
