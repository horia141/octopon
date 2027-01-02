const USD = new Intl.NumberFormat("en-US", {
  style: "currency",
  currency: "USD",
});

/** An amount of dollars, as in "$1.50". */
export function usdOf(amount: number): string {
  return USD.format(amount);
}
