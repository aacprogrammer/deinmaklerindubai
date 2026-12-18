// Cloudflare Pages Function: POST /api/subscribe
// Checks the Cloudflare Turnstile token, then passes the sign-up to the shared Brevo form
// (list "Dubai newsletter", double opt-in). Needs two Pages environment variables, set in
// the Cloudflare dashboard (never in this repo): TURNSTILE_SECRET and BREVO_FORM_URL.
export async function onRequestPost({ request, env }) {
  const back = (ok, msg) => new Response(JSON.stringify({ ok, msg }), {
    status: ok ? 200 : 400, headers: { "content-type": "application/json", "cache-control": "no-store" } });
  let f;
  try { f = await request.formData(); } catch { return back(false, "bad request"); }
  const email = String(f.get("EMAIL") || "").trim();
  const lang = String(f.get("LANGUAGE") || "1");
  if (String(f.get("email_address_check") || "")) return back(true, "ok");          // honeypot: pretend success
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email) || email.length > 254) return back(false, "email");
  if (!["1", "2"].includes(lang)) return back(false, "language");
  if (!env.TURNSTILE_SECRET || !env.BREVO_FORM_URL) return back(false, "not configured");
  const ts = new FormData();
  ts.append("secret", env.TURNSTILE_SECRET);
  ts.append("response", String(f.get("cf-turnstile-response") || ""));
  ts.append("remoteip", request.headers.get("CF-Connecting-IP") || "");
  const v = await fetch("https://challenges.cloudflare.com/turnstile/v0/siteverify", { method: "POST", body: ts }).then(r => r.json()).catch(() => ({}));
  if (!v.success) return back(false, "captcha");
  const b = new FormData();
  b.append("EMAIL", email); b.append("LANGUAGE", lang); b.append("email_address_check", ""); b.append("locale", "en");
  const r = await fetch(env.BREVO_FORM_URL, { method: "POST", body: b, headers: { "accept": "application/json" } }).catch(() => null);
  return back(!!r && r.status < 500, r ? "ok" : "brevo");
}
