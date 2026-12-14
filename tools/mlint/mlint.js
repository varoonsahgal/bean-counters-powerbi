// Reads JSON [{id, code}] on stdin, parses each snippet with @microsoft/powerquery-parser,
// prints JSON [{id, ok, error}] on stdout. A snippet may be a full `let ... in` query or a single expression.
const PQP = require("@microsoft/powerquery-parser");

async function check(code) {
  const res = await PQP.TaskUtils.tryLexParse(PQP.DefaultSettings, code);
  if (PQP.TaskUtils.isParseStageOk ? PQP.TaskUtils.isParseStageOk(res) : res.stage === "Parse" && res.resultKind === "Ok") return null;
  const err = res.error || (res.lexError) || res;
  let msg = (err && err.message) || JSON.stringify(err).slice(0, 300);
  if (err && err.innerError && err.innerError.message) msg = err.innerError.message;
  return msg;
}

(async () => {
  const input = JSON.parse(require("fs").readFileSync(0, "utf8"));
  const out = [];
  for (const s of input) {
    try {
      const e = await check(s.code);
      out.push({ id: s.id, ok: e === null, error: e });
    } catch (ex) { out.push({ id: s.id, ok: false, error: String(ex.message || ex) }); }
  }
  process.stdout.write(JSON.stringify(out));
})();
