import {
  strataColorVariablesCss,
  strataPalettes,
} from "#/core/infra/component/strata-tokens";

/** Makes a page of ours look like the web UI, and puts the name of the product in it. */
export function startPage(): void {
  const colors = document.createElement("style");
  colors.textContent = strataColorVariablesCss();
  document.head.append(colors);

  // Nobody is signed in here, so it goes by the device, also when that changes.
  const light = window.matchMedia("(prefers-color-scheme: light)");
  const follow = () => {
    const scheme: keyof typeof strataPalettes = light.matches
      ? "light"
      : "dark";
    document.documentElement.dataset.colorScheme = scheme;
  };
  follow();
  light.addEventListener("change", follow);

  document.title = __SHELL__.publicName;
  for (const element of document.querySelectorAll("[data-name]")) {
    element.textContent = __SHELL__.publicName;
  }
}
