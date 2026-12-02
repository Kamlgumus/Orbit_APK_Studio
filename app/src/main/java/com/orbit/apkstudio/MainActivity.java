package com.orbit.apkstudio;

import android.app.Activity;
import android.content.ActivityNotFoundException;
import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;
import android.webkit.JavascriptInterface;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.Toast;
import androidx.webkit.WebViewAssetLoader;
import java.io.File;
import java.io.FileOutputStream;
import java.nio.charset.StandardCharsets;

public class MainActivity extends Activity {
    private WebView webView;
    private ValueCallback<Uri[]> fileCallback;
    private static final int FILE_PICKER = 41;
    private static final int APK_PICKER = 42;

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        webView = new WebView(this);
        webView.setBackgroundColor(0xff080e19);
        webView.getSettings().setJavaScriptEnabled(true);
        webView.getSettings().setDomStorageEnabled(false);
        webView.getSettings().setAllowFileAccess(false);
        webView.getSettings().setAllowContentAccess(true);
        webView.addJavascriptInterface(new ShareBridge(), "AndroidBridge");
        WebViewAssetLoader assetLoader = new WebViewAssetLoader.Builder()
                .addPathHandler("/assets/", new WebViewAssetLoader.AssetsPathHandler(this))
                .build();
        webView.setWebViewClient(new WebViewClient() {
            @Override public android.webkit.WebResourceResponse shouldInterceptRequest(WebView view, WebResourceRequest request) {
                return assetLoader.shouldInterceptRequest(request.getUrl());
            }
            @Override public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) {
                Uri uri = request.getUrl();
                return !("https".equals(uri.getScheme()) && "appassets.androidplatform.net".equals(uri.getHost()));
            }
        });
        webView.setWebChromeClient(new WebChromeClient() {
            @Override public boolean onShowFileChooser(WebView view, ValueCallback<Uri[]> callback, FileChooserParams params) {
                if (fileCallback != null) fileCallback.onReceiveValue(null);
                fileCallback = callback;
                Intent intent = new Intent(Intent.ACTION_OPEN_DOCUMENT);
                intent.addCategory(Intent.CATEGORY_OPENABLE);
                intent.setType("application/zip");
                intent.putExtra(Intent.EXTRA_MIME_TYPES, new String[]{"application/zip", "application/x-zip-compressed", "application/octet-stream"});
                try { startActivityForResult(intent, FILE_PICKER); return true; }
                catch (ActivityNotFoundException ex) { fileCallback = null; return false; }
            }
        });
        setContentView(webView);
        webView.loadUrl("https://appassets.androidplatform.net/assets/index.html");
    }

    @Override protected void onActivityResult(int requestCode, int resultCode, Intent data) {
        super.onActivityResult(requestCode, resultCode, data);
        if (requestCode == FILE_PICKER && fileCallback != null) {
            Uri[] result = resultCode == RESULT_OK && data != null && data.getData() != null ? new Uri[]{data.getData()} : null;
            fileCallback.onReceiveValue(result);
            fileCallback = null;
        } else if (requestCode == APK_PICKER && resultCode == RESULT_OK && data != null && data.getData() != null) {
            Intent send = new Intent(Intent.ACTION_SEND);
            send.setType("application/vnd.android.package-archive");
            send.putExtra(Intent.EXTRA_STREAM, data.getData());
            send.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
            try { startActivity(Intent.createChooser(send, "APK dosyasını Quick Share ile gönder")); }
            catch (ActivityNotFoundException ex) { Toast.makeText(this, "Paylaşım uygulaması bulunamadı.", Toast.LENGTH_LONG).show(); }
        }
    }

    @Override public void onBackPressed() {
        if (webView != null && webView.canGoBack()) webView.goBack(); else super.onBackPressed();
    }

    public class ShareBridge {
        @JavascriptInterface public void shareDocument(String fileName, String mime, String content) {
            runOnUiThread(() -> {
                try {
                    if (content == null || content.length() > 2_000_000) throw new IllegalArgumentException("Dosya 2 MB sınırını aşıyor.");
                    String safeName = (fileName == null ? "orbit-document.txt" : fileName).replaceAll("[^A-Za-z0-9._-]", "_");
                    if (!safeName.endsWith(".json") && !safeName.endsWith(".md")) safeName = "orbit-document.txt";
                    File report = new File(getCacheDir(), safeName);
                    try (FileOutputStream out = new FileOutputStream(report)) {
                        out.write(content.getBytes(StandardCharsets.UTF_8));
                    }
                    Uri uri = androidx.core.content.FileProvider.getUriForFile(MainActivity.this,
                            getPackageName() + ".files", report);
                    Intent send = new Intent(Intent.ACTION_SEND);
                    send.setType("application/json".equals(mime) ? "application/json" : "text/markdown");
                    send.putExtra(Intent.EXTRA_STREAM, uri);
                    send.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
                    startActivity(Intent.createChooser(send, "ORBIT dosyasını paylaş"));
                } catch (Exception ex) {
                    Toast.makeText(MainActivity.this, "Paylaşım açılamadı: " + ex.getMessage(), Toast.LENGTH_LONG).show();
                }
            });
        }

        @JavascriptInterface public void shareApk() {
            runOnUiThread(() -> {
                Intent pick = new Intent(Intent.ACTION_OPEN_DOCUMENT);
                pick.addCategory(Intent.CATEGORY_OPENABLE);
                pick.setType("application/vnd.android.package-archive");
                try { startActivityForResult(pick, APK_PICKER); }
                catch (ActivityNotFoundException ex) { Toast.makeText(MainActivity.this, "Dosya seçici bulunamadı.", Toast.LENGTH_LONG).show(); }
            });
        }
    }
}
