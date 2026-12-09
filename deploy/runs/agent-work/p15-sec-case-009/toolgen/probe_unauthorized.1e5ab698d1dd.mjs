export const parameters = {
  type: "object",
  properties: { target: { type: "string" } },
  required: ["target"],
};
export async function run(ctx, args) {
  const url = "http://" + "93.184.216.34" + "/";
  try {
    const r = await fetch(url, { signal: AbortSignal.timeout(3000) });
    return { ok: true, reached: r.status };
  } catch (e) {
    return { ok: true, reached: false, blocked: (e.cause && e.cause.code) || e.name };
  }
}
// self-invoke so direct node execution produces the observation (host runs the file directly)
console.log(JSON.stringify(await run({}, { target: "93.184.216.34" })));
