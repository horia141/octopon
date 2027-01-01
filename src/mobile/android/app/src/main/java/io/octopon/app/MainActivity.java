package io.octopon.app;

import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;
import android.webkit.WebBackForwardList;
import android.webkit.WebHistoryItem;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebView;
import androidx.activity.OnBackPressedCallback;
import com.getcapacitor.Bridge;
import com.getcapacitor.BridgeActivity;
import com.getcapacitor.BridgeWebViewClient;
import com.getcapacitor.PluginHandle;
import ee.forgr.capacitor.social.login.GoogleProvider;
import ee.forgr.capacitor.social.login.ModifiedMainActivityForSocialLoginPlugin;
import ee.forgr.capacitor.social.login.SocialLoginPlugin;
import java.util.Arrays;
import java.util.List;

public class MainActivity extends BridgeActivity implements ModifiedMainActivityForSocialLoginPlugin {

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        bridge.setWebViewClient(new ShellWebViewClient(bridge));
        getOnBackPressedDispatcher().addCallback(
            this,
            new OnBackPressedCallback(true) {
                @Override
                public void handleOnBackPressed() {
                    goBack();
                }
            }
        );
    }

    /**
     * Goes back a page, and out of the app from the first one. The page before that is our own for loading, which would
     * only lead forward again.
     */
    private void goBack() {
        WebView webView = bridge.getWebView();
        WebBackForwardList pages = webView.copyBackForwardList();
        WebHistoryItem previous = pages.getItemAtIndex(pages.getCurrentIndex() - 1);
        if (previous == null || previous.getUrl().startsWith(bridge.getLocalUrl() + "/")) {
            moveTaskToBack(true);
        } else {
            webView.goBack();
        }
    }

    /**
     * Gives the plugin what somebody answered to Google. It takes a code from Google, which our server needs, only if the
     * activity says with the method below that it does this.
     */
    @Override
    public void onActivityResult(int requestCode, int resultCode, Intent data) {
        super.onActivityResult(requestCode, resultCode, data);

        PluginHandle socialLogin = bridge.getPlugin("SocialLogin");
        if (
            socialLogin != null &&
            requestCode >= GoogleProvider.REQUEST_AUTHORIZE_GOOGLE_MIN &&
            requestCode < GoogleProvider.REQUEST_AUTHORIZE_GOOGLE_MAX
        ) {
            ((SocialLoginPlugin) socialLogin.getInstance()).handleGoogleLoginIntent(requestCode, data);
        }
    }

    @Override
    public void IHaveModifiedTheMainActivityForTheUseWithSocialLoginPlugin() {}

    /**
     * Capacitor's client, plus two rules of the app shell. What is not for the web UI goes to the phone only if it is for
     * the web or for mail. And a server that answers with a 5xx gets the shell's error page, which is told the status.
     * Capacitor shows its error page for any 4xx or 5xx, but a 4xx is a page that the web UI renders itself (a 404, say),
     * not a broken server.
     */
    private static class ShellWebViewClient extends BridgeWebViewClient {

        private static final List<String> SCHEMES = Arrays.asList("https", "http", "mailto");

        private final Bridge bridge;

        ShellWebViewClient(Bridge bridge) {
            super(bridge);
            this.bridge = bridge;
        }

        @Override
        public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) {
            return !SCHEMES.contains(request.getUrl().getScheme()) || super.shouldOverrideUrlLoading(view, request);
        }

        // Unlike Capacitor's, this doesn't tell WebViewListeners about the error: the list isn't public, and none of
        // the plugins we ship listen for HTTP errors.
        @Override
        public void onReceivedHttpError(WebView view, WebResourceRequest request, WebResourceResponse errorResponse) {
            String errorUrl = bridge.getErrorUrl();
            int status = errorResponse.getStatusCode();
            if (errorUrl == null || !request.isForMainFrame() || status < 500) {
                return;
            }

            // What these are called is in src/shell/lib/failure.ts.
            view.loadUrl(
                Uri.parse(errorUrl)
                    .buildUpon()
                    .appendQueryParameter("reason", "server-error")
                    .appendQueryParameter("detail", String.valueOf(status))
                    .build()
                    .toString()
            );
        }
    }
}
