package com.trailtab.app;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.ActivityNotFoundException;
import android.content.Context;
import android.content.DialogInterface;
import android.content.Intent;
import android.content.SharedPreferences;
import android.os.Build;
import java.io.InputStream;
import java.io.PrintWriter;
import java.io.StringWriter;
import java.util.LinkedHashSet;
import java.util.List;

/** Remembers why the app last closed unexpectedly and offers to share it. Nothing is sent unless the user chooses Share. */
class CrashLog {
    static SharedPreferences prefs(Context c) { return c.getSharedPreferences("trailtab", Context.MODE_PRIVATE); }

    static void install(final Context c) {
        final Thread.UncaughtExceptionHandler system = Thread.getDefaultUncaughtExceptionHandler();
        Thread.setDefaultUncaughtExceptionHandler(new Thread.UncaughtExceptionHandler() {
            @Override public void uncaughtException(Thread t, Throwable e) {
                try {
                    StringWriter w = new StringWriter();
                    e.printStackTrace(new PrintWriter(w));
                    note(c, w.toString());
                } catch (Throwable ignored) { /* the original crash matters more */ }
                if (system != null) system.uncaughtException(t, e);
            }
        });
    }

    static void note(Context c, String text) { prefs(c).edit().putString("crash", text).commit(); }

    /** From Android 11 the system records why a process ended, including graphics driver crashes that Java code cannot catch. */
    private static String systemReason(Context c) {
        if (Build.VERSION.SDK_INT < 30) return null;
        try {
            Object manager = c.getSystemService(Context.ACTIVITY_SERVICE);
            List<?> list = (List<?>) manager.getClass().getMethod("getHistoricalProcessExitReasons", String.class, int.class, int.class).invoke(manager, c.getPackageName(), 0, 5);
            SharedPreferences p = prefs(c);
            long seen = p.getLong("exitSeen", 0), newest = seen;
            String text = null;
            for (Object o : list) {
                Class<?> k = o.getClass();
                long when = (Long) k.getMethod("getTimestamp").invoke(o);
                int reason = (Integer) k.getMethod("getReason").invoke(o);
                newest = Math.max(newest, when);
                String name = reason == 4 ? "app error" : reason == 5 ? "native crash" : reason == 6 ? "not responding" : reason == 7 ? "start failure" : null;
                if (when > seen && name != null && text == null) text = name + " in " + k.getMethod("getProcessName").invoke(o) + ": " + k.getMethod("getDescription").invoke(o) + trace(k.getMethod("getTraceInputStream").invoke(o));
            }
            p.edit().putLong("exitSeen", newest).commit();
            return text;
        } catch (Exception e) { return null; }
    }

    /** Android 12 and later keep a crash trace. Only the names of the libraries and functions involved are taken from it. */
    static String trace(Object stream) {
        if (!(stream instanceof InputStream)) return "";
        LinkedHashSet<String> names = new LinkedHashSet<String>();
        try {
            InputStream in = (InputStream) stream;
            try {
                StringBuilder word = new StringBuilder();
                byte[] part = new byte[65536];
                for (int n, total = 0; total < 4000000 && names.size() < 14 && (n = in.read(part)) > 0; total += n)
                    for (int i = 0; i < n && names.size() < 14; i++) {
                        if (part[i] > 32 && part[i] < 127) { if (word.length() < 200) word.append((char) part[i]); continue; }
                        String w = word.toString();
                        word.setLength(0);
                        if (w.contains(".so") || w.startsWith("_Z") || w.startsWith("SIG")) names.add(w.substring(w.lastIndexOf('/') + 1));
                    }
            } finally { in.close(); }
        } catch (Exception e) { /* the short reason is still useful */ }
        return names.isEmpty() ? "" : "\n" + names;
    }

    static void offer(final Activity a) {
        String java = prefs(a).getString("crash", null), system = systemReason(a);
        if (java == null && system == null) return;
        prefs(a).edit().remove("crash").commit();
        if (java != null && java.length() > 6000) java = java.substring(0, 6000);
        final String report = "TrailTab 1.12 on " + Build.MANUFACTURER + " " + Build.MODEL + ", Android " + Build.VERSION.RELEASE
            + "\nLast time: " + (system == null ? "" : system + "\n") + (java == null ? "" : java);
        new AlertDialog.Builder(a).setTitle("TrailTab closed unexpectedly").setMessage(report)
            .setPositiveButton("Share", new DialogInterface.OnClickListener() { @Override public void onClick(DialogInterface d, int w) {
                try { a.startActivity(Intent.createChooser(new Intent(Intent.ACTION_SEND).setType("text/plain").putExtra(Intent.EXTRA_TEXT, report), "Share report")); }
                catch (ActivityNotFoundException e) { /* nothing can share text */ }
            }}).setNegativeButton("Close", null).show();
    }
}
