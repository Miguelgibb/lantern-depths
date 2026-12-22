package com.lanterndepths.game;

import android.app.Activity;
import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;
import android.view.View;
import android.webkit.RenderProcessGoneDetail;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import java.io.ByteArrayInputStream;
import java.io.IOException;
import java.util.Collections;

/** Shows the game, which is stored inside the app, in a full-screen web view. Nothing is loaded from the internet. */
public class MainActivity extends Activity {
  // a reserved address that never exists on the real internet; every request to it is answered from the app's own files
  private static final String HOST = "appassets.androidplatform.net";
  private WebView web;
  private ValueCallback<Uri[]> picker;
  private long restarted;

  @Override protected void onCreate(Bundle state) {
    super.onCreate(state);
    openGame();
  }

  private void openGame() {
    web = new WebView(this);
    web.setBackgroundColor(0xFF120C07);
    WebSettings s = web.getSettings();
    s.setJavaScriptEnabled(true);
    s.setDomStorageEnabled(true);
    s.setMediaPlaybackRequiresUserGesture(false);
    s.setAllowFileAccess(false);
    s.setTextZoom(100);
    web.setWebViewClient(new WebViewClient() {
      @Override public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest r) {
        Uri u = r.getUrl();
        if ("blob".equals(u.getScheme()) || "data".equals(u.getScheme())) return null;
        if (HOST.equals(u.getHost())) {
          String p = u.getPath();
          if (p == null || p.equals("/")) p = "/index.html";
          try { return new WebResourceResponse(mime(p), p.endsWith(".html") ? "utf-8" : null, getAssets().open(p.substring(1))); } catch (IOException e) { /* not one of ours */ }
        }
        return new WebResourceResponse("text/plain", "utf-8", 404, "Not found", Collections.<String, String>emptyMap(), new ByteArrayInputStream(new byte[0]));
      }
      // Android may stop the page while the app is in the background to free memory. Start it again; the run is saved every turn.
      @Override public boolean onRenderProcessGone(WebView v, RenderProcessGoneDetail d) {
        long now = System.currentTimeMillis();
        v.destroy();
        if (now - restarted < 10000) { finish(); return true; } // do not loop if it keeps failing
        restarted = now;
        openGame();
        return true;
      }
      @Override public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) { return !HOST.equals(r.getUrl().getHost()); }
    });
    web.setWebChromeClient(new WebChromeClient() {
      @Override public boolean onShowFileChooser(WebView v, ValueCallback<Uri[]> cb, FileChooserParams params) {
        if (picker != null) picker.onReceiveValue(null);
        picker = cb;
        try { startActivityForResult(new Intent(Intent.ACTION_GET_CONTENT).addCategory(Intent.CATEGORY_OPENABLE).setType("audio/*"), 1); }
        catch (Exception e) { picker = null; return false; }
        return true;
      }
    });
    setContentView(web);
    web.loadUrl("https://" + HOST + "/index.html");
  }

  private static String mime(String p) {
    return p.endsWith(".html") ? "text/html" : p.endsWith(".woff2") ? "font/woff2" : p.endsWith(".png") ? "image/png" : "application/octet-stream";
  }

  @Override protected void onActivityResult(int code, int result, Intent data) {
    if (code != 1 || picker == null) return;
    picker.onReceiveValue(WebChromeClient.FileChooserParams.parseResult(result, data));
    picker = null;
  }

  @SuppressWarnings("deprecation")
  @Override public void onWindowFocusChanged(boolean focus) {
    super.onWindowFocusChanged(focus);
    if (focus) getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY | View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
        | View.SYSTEM_UI_FLAG_LAYOUT_STABLE | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION);
  }

  @SuppressWarnings("deprecation")
  @Override public void onBackPressed() {
    web.evaluateJavascript("!!(window.gameBack && window.gameBack())", handled -> { if (!"true".equals(handled)) moveTaskToBack(true); });
  }

  @Override protected void onPause() { web.onPause(); super.onPause(); }
  @Override protected void onResume() { super.onResume(); web.onResume(); }
  @Override protected void onDestroy() { web.destroy(); super.onDestroy(); }
}
