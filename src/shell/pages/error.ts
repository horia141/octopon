import { describeFailure } from "#/shell/lib/failure";
import { startPage } from "#/shell/lib/start-page";
import * as adapter from "#adapter";

startPage();
document.getElementById("problem")!.textContent = describeFailure(
  new URLSearchParams(window.location.search),
);
document.getElementById("retry")!.addEventListener("click", () => {
  window.location.href = "index.html";
});
const { quit } = adapter;
if (quit !== null) {
  const button = document.getElementById("quit")!;
  button.hidden = false;
  button.addEventListener("click", () => quit());
}
await adapter.init();
