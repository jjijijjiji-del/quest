package com.cury.listenmoney;

import android.os.Bundle;
import android.view.View;
import android.webkit.WebView;

import androidx.core.graphics.Insets;
import androidx.core.view.ViewCompat;
import androidx.core.view.WindowInsetsCompat;

import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {
    @Override
    public void onCreate(Bundle savedInstanceState) {
        registerPlugin(SpeechInputPlugin.class);
        registerPlugin(RawRecorderPlugin.class);
        super.onCreate(savedInstanceState);
        // 화면 끝에서 당겼을 때 늘어나는 효과와 오른쪽 스크롤 막대를 없앰 (문제 풀 때 화면이 움직이지 않게)
        WebView wv = getBridge().getWebView();
        wv.setOverScrollMode(View.OVER_SCROLL_NEVER);
        wv.setVerticalScrollBarEnabled(false);
        wv.setHorizontalScrollBarEnabled(false);
        // 받아쓰기: 키보드가 올라오면 화면(웹뷰)을 키보드 위까지로 줄임.
        // 안드로이드 15부터는 앱이 화면 끝까지 그려져서(edge-to-edge) 키보드가 화면을 덮기만 하고 줄여 주지 않음.
        // 아래 시스템 막대 높이는 이미 비워져 있으니 키보드 높이에서 그만큼 빼고 둠.
        View root = findViewById(android.R.id.content);
        ViewCompat.setOnApplyWindowInsetsListener(root, (v, insets) -> {
            Insets ime = insets.getInsets(WindowInsetsCompat.Type.ime());
            Insets nav = insets.getInsets(WindowInsetsCompat.Type.navigationBars());
            int pad = ime.bottom > 0 ? Math.max(0, ime.bottom - nav.bottom) : 0;
            if (v.getPaddingBottom() != pad) v.setPadding(v.getPaddingLeft(), v.getPaddingTop(), v.getPaddingRight(), pad);
            return insets;
        });
    }
}
