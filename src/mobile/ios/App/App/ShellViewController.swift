import Capacitor
import UIKit
import WebKit

/// Capacitor's bridge, plus the rules of the app shell in
/// `ShellNavigationDelegate`.
class ShellViewController: CAPBridgeViewController {
    // The web view only holds its navigation delegate weakly.
    private var navigationDelegate: ShellNavigationDelegate?

    override func capacitorDidLoad() {
        super.capacitorDidLoad()

        guard let webView = webView,
              let capacitorDelegate = webView.navigationDelegate,
              let config = bridge?.config else {
            return
        }

        let delegate = ShellNavigationDelegate(wrapping: capacitorDelegate, config: config)
        navigationDelegate = delegate
        webView.navigationDelegate = delegate
    }
}

/// Stands in front of Capacitor's navigation delegate, and forwards everything
/// to it except what it does differently:
///
/// - A server that answers with a 5xx gets the shell's error page, just like one
///   that can't be reached. Capacitor itself only shows it for the latter.
/// - A page that was left before it loaded is no error.
/// - What is not for the web UI goes to the phone only if it is for the web or
///   for mail. Capacitor gives it anything.
/// - A link that asks for a new window gets this one, if it is for the web UI.
final class ShellNavigationDelegate: NSObject, WKNavigationDelegate {
    private static let outsideSchemes = ["https", "http", "mailto"]

    private let wrapped: WKNavigationDelegate
    private let config: InstanceConfiguration
    // Cancelling a response makes WebKit fail the navigation, which Capacitor
    // would answer by loading its plain error page over ours.
    private var isShowingErrorPage = false

    init(wrapping wrapped: WKNavigationDelegate, config: InstanceConfiguration) {
        self.wrapped = wrapped
        self.config = config
    }

    override func responds(to aSelector: Selector!) -> Bool {
        super.responds(to: aSelector) || wrapped.responds(to: aSelector)
    }

    override func forwardingTarget(for aSelector: Selector!) -> Any? {
        wrapped.responds(to: aSelector) ? wrapped : super.forwardingTarget(for: aSelector)
    }

    func webView(
        _ webView: WKWebView,
        decidePolicyFor navigationAction: WKNavigationAction,
        decisionHandler: @escaping (WKNavigationActionPolicy) -> Void
    ) {
        let request = navigationAction.request
        let isForNewWindow = navigationAction.targetFrame == nil
        let isForMainFrame = isForNewWindow || navigationAction.targetFrame?.isMainFrame == true

        if isForMainFrame, let url = request.url {
            let scheme = url.scheme?.lowercased() ?? ""
            if scheme != config.localURL.scheme, !Self.outsideSchemes.contains(scheme) {
                decisionHandler(.cancel)
                return
            }
            if isForNewWindow, let host = url.host, config.shouldAllowNavigation(to: host) {
                decisionHandler(.cancel)
                webView.load(request)
                return
            }
        }

        wrapped.webView?(webView, decidePolicyFor: navigationAction, decisionHandler: decisionHandler)
    }

    func webView(
        _ webView: WKWebView,
        decidePolicyFor navigationResponse: WKNavigationResponse,
        decisionHandler: @escaping (WKNavigationResponsePolicy) -> Void
    ) {
        guard navigationResponse.isForMainFrame,
              let response = navigationResponse.response as? HTTPURLResponse,
              response.statusCode >= 500,
              let errorPage = errorPageURL(status: response.statusCode) else {
            decisionHandler(.allow)
            return
        }

        isShowingErrorPage = true
        decisionHandler(.cancel)
        webView.load(URLRequest(url: errorPage))
    }

    func webView(
        _ webView: WKWebView,
        didFailProvisionalNavigation navigation: WKNavigation!,
        withError error: Error
    ) {
        if isShowingErrorPage {
            isShowingErrorPage = false
            return
        }
        if wasLeft(error) {
            return
        }

        wrapped.webView?(webView, didFailProvisionalNavigation: navigation, withError: error)
    }

    func webView(_ webView: WKWebView, didFail navigation: WKNavigation!, withError error: Error) {
        if wasLeft(error) {
            return
        }

        wrapped.webView?(webView, didFail: navigation, withError: error)
    }

    private func wasLeft(_ error: Error) -> Bool {
        (error as? URLError)?.code == .cancelled
    }

    // What these are called is in src/shell/lib/failure.ts.
    private func errorPageURL(status: Int) -> URL? {
        guard let errorURL = config.errorPathURL,
              var components = URLComponents(url: errorURL, resolvingAgainstBaseURL: false) else {
            return nil
        }

        components.queryItems = [
            URLQueryItem(name: "reason", value: "server-error"),
            URLQueryItem(name: "detail", value: String(status))
        ]
        return components.url
    }
}
