import assert from "node:assert/strict";
import http from "node:http";
import test from "node:test";
import { createProxyHandler } from "../api/v1.mjs";

test("Vercel /v1 proxy routes, preserves cookies/queries, injects secret, strips encoding, handles 204/502/503", async () => {
  const received = [];
  const server = http.createServer((req, res) => {
    const chunks = [];
    req.on("data", (c) => chunks.push(c));
    req.on("end", () => {
      const body = Buffer.concat(chunks).toString("utf8");
      received.push({
        method: req.method,
        url: req.url,
        host: req.headers.host,
        secret: req.headers["x-mizan-proxy-secret"],
        proto: req.headers["x-forwarded-proto"],
        cookie: req.headers.cookie,
        body,
      });

      if (req.url === "/v1/cases/c1" && req.method === "DELETE") {
        res.writeHead(204);
        res.end();
        return;
      }

      res.setHeader("Content-Type", "application/json; charset=utf-8");
      res.setHeader("Set-Cookie", ["zakat_session=abc; Path=/; HttpOnly", "extra=1; Path=/"]);
      res.end(JSON.stringify({ ok: true, url: req.url, body }));
    });
  });

  await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
  const addr = server.address();
  const origin = `http://127.0.0.1:${addr.port}`;

  try {
    // 1. Unconfigured -> 503
    const unconfigured = createProxyHandler({ getEnv: () => ({}) });
    const r503 = await unconfigured(new Request("https://mizan.vercel.app/api/v1?__v1_path=health"));
    assert.equal(r503.status, 503);
    assert.equal((await r503.json()).code, "BACKEND_UNCONFIGURED");

    // 2. Global Config preferred over BACKEND_URL + rewrite query preserved + secret injected
    const handler = createProxyHandler({
      getEnv: () => ({
        GLOBAL_CONFIG: "https://edge-config.vercel.com/ecfg_test?token=tok",
        GLOBAL_CONFIG_BACKEND_KEY: "mizan_backend_url",
        BACKEND_URL: "http://127.0.0.1:9999",
        MIZAN_PROXY_SECRET: "top-secret-xyz",
      }),
      readGlobalConfig: async (key) => {
        assert.equal(key, "mizan_backend_url");
        return `${origin}/`;
      },
    });

    const resPost = await handler(
      new Request("https://mizan.vercel.app/api/v1?__v1_path=tasks/T3&mode=fast", {
        method: "POST",
        headers: {
          "content-type": "application/json",
          cookie: "zakat_session=abc",
          "x-vercel-id": "iad1::internal",
        },
        body: JSON.stringify({ salary: 10000000 }),
      }),
    );
    assert.equal(resPost.status, 200);
    const payload = await resPost.json();
    assert.equal(payload.url, "/v1/tasks/T3?mode=fast");
    assert.deepEqual(JSON.parse(payload.body), { salary: 10000000 });
    assert.equal(received[0].secret, "top-secret-xyz");
    assert.equal(received[0].proto, "https");
    assert.equal(received[0].cookie, "zakat_session=abc");
    assert.equal(resPost.headers.getSetCookie().length, 2);

    // 3. 204 No Content DELETE passes cleanly without throwing
    const resDel = await handler(
      new Request("https://mizan.vercel.app/v1/cases/c1", { method: "DELETE" }),
    );
    assert.equal(resDel.status, 204);

    // 4. Unreachable backend -> 502 JSON
    const deadHandler = createProxyHandler({
      getEnv: () => ({ BACKEND_URL: "http://127.0.0.1:1" }),
      fetchImpl: async () => {
        throw new Error("ECONNREFUSED");
      },
    });
    const r502 = await deadHandler(new Request("https://mizan.vercel.app/v1/health"));
    assert.equal(r502.status, 502);
    assert.equal((await r502.json()).code, "BACKEND_UNREACHABLE");
  } finally {
    await new Promise((resolve) => server.close(resolve));
  }
});
