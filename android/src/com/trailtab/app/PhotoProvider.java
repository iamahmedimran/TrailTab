package com.trailtab.app;

import android.content.ContentProvider;
import android.content.ContentValues;
import android.content.Context;
import android.database.Cursor;
import android.database.MatrixCursor;
import android.net.Uri;
import android.os.ParcelFileDescriptor;
import java.io.File;
import java.io.FileNotFoundException;

/** Lets the camera app write one photo into the app's private cache. Not exported: access is granted per photo. */
public class PhotoProvider extends ContentProvider {
    static final String AUTHORITY = "com.trailtab.app.photos";
    private static int count;

    private static File folder(Context c) { File d = new File(c.getCacheDir(), "photos"); d.mkdirs(); return d; }

    static synchronized File newFile(Context c) { return new File(folder(c), "memo" + System.currentTimeMillis() + "x" + count++ + ".jpg"); }

    static Uri uri(File f) { return Uri.parse("content://" + AUTHORITY + "/" + f.getName()); }

    /** The page keeps its own reduced copies, so files left from earlier sessions are not needed. */
    static void clear(Context c) { File[] old = folder(c).listFiles(); if (old != null) for (File f : old) f.delete(); }

    private File file(Uri u) throws FileNotFoundException {
        String n = u.getLastPathSegment();
        if (n == null || !n.matches("memo[0-9]+x[0-9]+\\.jpg")) throw new FileNotFoundException("Unknown photo");
        return new File(folder(getContext()), n);
    }

    @Override public boolean onCreate() { return true; }

    @Override public ParcelFileDescriptor openFile(Uri u, String mode) throws FileNotFoundException {
        return ParcelFileDescriptor.open(file(u), ParcelFileDescriptor.parseMode(mode));
    }

    @Override public String getType(Uri u) { return "image/jpeg"; }

    @Override public Cursor query(Uri u, String[] columns, String where, String[] args, String order) {
        if (columns == null) columns = new String[] {"_display_name", "_size"};
        MatrixCursor c = new MatrixCursor(columns, 1);
        try {
            File f = file(u);
            Object[] row = new Object[columns.length];
            for (int i = 0; i < columns.length; i++) row[i] = "_display_name".equals(columns[i]) ? f.getName() : "_size".equals(columns[i]) ? (Object) f.length() : null;
            c.addRow(row);
        } catch (FileNotFoundException e) { /* no row */ }
        return c;
    }

    @Override public Uri insert(Uri u, ContentValues v) { return null; }
    @Override public int delete(Uri u, String where, String[] args) { return 0; }
    @Override public int update(Uri u, ContentValues v, String where, String[] args) { return 0; }
}
