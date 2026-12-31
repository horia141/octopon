import { OS_COLOR_SCHEME_COOKIE_NAME } from "#/core/infra/names";

/**
 * Puts the device's color scheme on the page before it is first drawn, and
 * keeps it in a cookie so the server knows it the next time.
 */
export function ApplyColorSchemeScript() {
  const script = `(function(){
  var scheme = window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
  document.documentElement.setAttribute("data-color-scheme", scheme);
  document.cookie = "${OS_COLOR_SCHEME_COOKIE_NAME}=" + scheme + "; Path=/; Max-Age=31536000; SameSite=Lax";
})();`;
  return <script dangerouslySetInnerHTML={{ __html: script }} />;
}
