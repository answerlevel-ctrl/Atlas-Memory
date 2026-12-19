package com.atlas.manager;

import android.app.Activity;
import android.os.Bundle;
import android.view.View;
import android.webkit.WebChromeClient;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.Button;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.TextView;
import android.content.SharedPreferences;
import android.graphics.Color;

public class MainActivity extends Activity {
    private static final String PREFS = "atlas_manager";
    private static final String KEY_URL = "server_url";
    private WebView webView;
    private EditText urlInput;
    private TextView status;

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        SharedPreferences prefs = getSharedPreferences(PREFS, MODE_PRIVATE);

        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setPadding(12, 12, 12, 12);
        root.setBackgroundColor(Color.WHITE);

        TextView title = new TextView(this);
        title.setText("Atlas Manager");
        title.setTextSize(20);
        root.addView(title);

        urlInput = new EditText(this);
        urlInput.setSingleLine(true);
        urlInput.setHint("배포된 HTTPS 서버 주소");
        urlInput.setText(prefs.getString(KEY_URL, "https://YOUR-ATLAS-SERVER"));
        root.addView(urlInput);

        Button connect = new Button(this);
        connect.setText("서버 연결");
        root.addView(connect);

        status = new TextView(this);
        status.setText("서버 주소를 설정하세요.");
        root.addView(status);

        webView = new WebView(this);
        webView.getSettings().setJavaScriptEnabled(true);
        webView.getSettings().setDomStorageEnabled(true);
        webView.setWebViewClient(new WebViewClient() {
            @Override public void onPageFinished(WebView view, String url) {
                status.setText("연결됨: " + url);
            }
            @Override public void onReceivedError(WebView view, android.webkit.WebResourceRequest request,
                                                   android.webkit.WebResourceError error) {
                if (request.isForMainFrame()) status.setText("연결 오류: " + error.getDescription());
            }
        });
        webView.setWebChromeClient(new WebChromeClient());
        root.addView(webView, new LinearLayout.LayoutParams(
            LinearLayout.LayoutParams.MATCH_PARENT, 0, 1f));

        connect.setOnClickListener(v -> connectToServer(prefs));
        setContentView(root);
    }

    private void connectToServer(SharedPreferences prefs) {
        String url = urlInput.getText().toString().trim();
        if (!url.startsWith("https://") && !url.equals("http://10.0.2.2:8000")) {
            status.setText("보안을 위해 HTTPS 주소를 입력하세요. 로컬 에뮬레이터만 예외입니다.");
            return;
        }
        prefs.edit().putString(KEY_URL, url).apply();
        status.setText("연결 중…");
        webView.loadUrl(url);
    }

    @Override public void onBackPressed() {
        if (webView != null && webView.canGoBack()) webView.goBack();
        else super.onBackPressed();
    }
}
