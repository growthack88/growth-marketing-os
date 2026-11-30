/* Growth Marketing OS — share-link helpers. Scenario state lives in the URL hash (#s=…), never on a server. */
(function (root) {
  function toBase64Url(str) {
    const bytes = typeof TextEncoder !== "undefined" ? new TextEncoder().encode(str) : Buffer.from(str, "utf8");
    let bin = "";
    bytes.forEach((b) => { bin += String.fromCharCode(b); });
    const b64 = typeof btoa !== "undefined" ? btoa(bin) : Buffer.from(bin, "binary").toString("base64");
    return b64.replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
  }
  function fromBase64Url(s) {
    const b64 = s.replace(/-/g, "+").replace(/_/g, "/") + "===".slice((s.length + 3) % 4);
    const bin = typeof atob !== "undefined" ? atob(b64) : Buffer.from(b64, "base64").toString("binary");
    const bytes = Uint8Array.from(bin, (c) => c.charCodeAt(0));
    return typeof TextDecoder !== "undefined" ? new TextDecoder().decode(bytes) : Buffer.from(bytes).toString("utf8");
  }
  /** Encode a plain object for a URL hash. */
  function encodeState(obj) { return toBase64Url(JSON.stringify(obj)); }
  /** Decode; returns null on any malformed input instead of throwing. */
  function decodeState(s) {
    if (!s || typeof s !== "string") return null;
    try { const v = JSON.parse(fromBase64Url(s)); return v && typeof v === "object" ? v : null; } catch (e) { return null; }
  }
  /** Read a hash param (default "s") from a hash string like "#s=…&b=…". */
  function readHash(hash, key) {
    const h = (hash || "").replace(/^#/, "");
    const params = new URLSearchParams(h);
    return params.get(key || "s");
  }
  /** Build an absolute share URL for the current page with the given hash params. */
  function buildUrl(base, params) {
    const clean = String(base).split("#")[0];
    const q = new URLSearchParams();
    Object.keys(params).forEach((k) => { if (params[k] != null) q.set(k, params[k]); });
    return clean + "#" + q.toString();
  }
  async function copy(text) {
    try { await navigator.clipboard.writeText(text); return true; } catch (e) { return false; }
  }
  const api = { encodeState, decodeState, readHash, buildUrl, copy };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.GMOS = api;
})(typeof window !== "undefined" ? window : globalThis);
