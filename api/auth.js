// Login for the content editor (/admin) with GitHub, as a Vercel function.
// Setup once: create a GitHub OAuth App with callback URL https://j3d.ai/api/auth
// and set GITHUB_CLIENT_ID and GITHUB_CLIENT_SECRET in Vercel.
// Step 1: /api/auth?provider=github  -> redirect to GitHub
// Step 2: /api/auth?code=...         -> exchange the code, hand the token to the editor window
export default async function handler(req, res) {
  const { GITHUB_CLIENT_ID: id, GITHUB_CLIENT_SECRET: secret } = process.env;
  if (!id || !secret) return res.status(500).send("Editor login is not configured.");
  const url = new URL(req.url, `https://${req.headers.host}`);
  const code = url.searchParams.get("code");

  if (!code) {
    const state = crypto.randomUUID();
    res.setHeader("Set-Cookie", `cms_state=${state}; Path=/api/auth; HttpOnly; Secure; SameSite=Lax; Max-Age=600`);
    const to = new URL("https://github.com/login/oauth/authorize");
    to.searchParams.set("client_id", id);
    to.searchParams.set("scope", "repo");
    to.searchParams.set("state", state);
    return res.redirect(302, to.toString());
  }

  const cookieState = /(?:^|; )cms_state=([^;]+)/.exec(req.headers.cookie || "")?.[1];
  if (!cookieState || cookieState !== url.searchParams.get("state")) return res.status(400).send("Login expired. Please try again.");

  const r = await fetch("https://github.com/login/oauth/access_token", {
    method: "POST",
    headers: { Accept: "application/json", "Content-Type": "application/json" },
    body: JSON.stringify({ client_id: id, client_secret: secret, code }),
  });
  const data = await r.json();
  const ok = Boolean(data.access_token);
  const payload = ok ? { token: data.access_token, provider: "github" } : { error: "Login failed" };
  const msg = `authorization:github:${ok ? "success" : "error"}:${JSON.stringify(payload)}`;
  res.setHeader("Content-Type", "text/html; charset=utf-8");
  res.send(`<!doctype html><script>
    (function () {
      var origin = "https://${req.headers.host}";
      function receive(e) { if (e.origin !== origin) return; window.opener.postMessage(${JSON.stringify(msg)}, origin); window.removeEventListener("message", receive); }
      window.addEventListener("message", receive);
      window.opener && window.opener.postMessage("authorizing:github", origin);
    })();
  </script>`);
}
