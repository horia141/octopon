/** Only says that this process is up. */
export async function loader() {
  return Response.json("OK");
}
