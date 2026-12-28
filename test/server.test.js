import { test, after } from "node:test";
import assert from "node:assert/strict";
import { spawn } from "node:child_process";
import { once } from "node:events";
import { fileURLToPath } from "node:url";
import { mockApi } from "./mock-api.js";

const serverFile = fileURLToPath(new URL("../server.js", import.meta.url));
const cleanup = [];
after(() => cleanup.forEach((fn) => fn()));

function launch(env) {
  const child = spawn(process.execPath, [serverFile], {
    env: { PATH: process.env.PATH, HOST: "127.0.0.1", PORT: "0", MODEL: "claude-opus-5-6", APP_PASSWORD: "", ANTHROPIC_API_KEY: "kunci-tes", ...env },
  });
  cleanup.push(() => child.kill());
  return child;
}

async function start(reply, env = {}) {
  const api = await mockApi(reply);
  cleanup.push(() => (api.server.closeAllConnections(), api.server.close()));
  const child = launch({ ANTHROPIC_BASE_URL: api.url, ...env });
  const [line] = await once(child.stdout, "data");
  return { api, url: String(line).match(/http:\/\/\S+/)[0] };
}

const post = (url, body, headers = {}, signal) =>
  fetch(url + "/api/chat", { method: "POST", headers: { "Content-Type": "application/json", ...headers }, body: JSON.stringify(body), signal });
const events = async (res) => (await res.text()).trim().split("\n").map((l) => JSON.parse(l));
const hello = { messages: [{ role: "user", content: "halo" }] };

test("jawaban mengalir dan kunci dikirim dari server", async () => {
  const { api, url } = await start(() => ({ chunks: ["Ha", "lo!"] }));
  assert.deepEqual(await events(await post(url, hello)), [{ text: "Ha" }, { text: "lo!" }, { done: true, stop: "end_turn" }]);
  const [{ headers, body }] = api.requests;
  assert.equal(headers.authorization, "Bearer kunci-tes");
  assert.equal(body.model, "claude-opus-5-6");
  assert.equal(body.fallbacks, "default");
  assert.deepEqual(body.messages, hello.messages);
});

test("kunci tidak pernah ada di file yang dikirim ke browser", async () => {
  const { url } = await start(() => ({}));
  for (const path of ["/", "/app.js", "/style.css", "/vendor/marked.js", "/vendor/purify.js", "/manifest.webmanifest"]) {
    const res = await fetch(url + path);
    assert.equal(res.status, 200, path);
    assert.ok(!(await res.text()).includes("kunci-tes"), path);
  }
  for (const path of ["/.env", "/../.env", "/server.js"]) assert.equal((await fetch(url + path)).status, 404, path);
});

test("Haiku dipanggil tanpa fallbacks", async () => {
  const { api, url } = await start(() => ({ chunks: ["ok"] }), { MODEL: "claude-haiku-5-5" });
  await events(await post(url, hello));
  assert.equal(api.requests[0].body.fallbacks, undefined);
});

test("kunci salah menghasilkan pesan yang jelas", async () => {
  const { url } = await start(() => ({ status: 401 }));
  assert.match((await events(await post(url, hello)))[0].error, /Kunci API ditolak/);
});

test("kata sandi melindungi API", async () => {
  const { api, url } = await start(() => ({ chunks: ["ok"] }), { APP_PASSWORD: "rahasia é" });
  assert.equal((await post(url, hello)).status, 401);
  assert.equal((await post(url, hello, { "X-App-Password": "salah" })).status, 401);
  assert.equal(api.requests.length, 0);
  assert.equal((await post(url, hello, { "X-App-Password": encodeURIComponent("rahasia é") })).status, 200);
});

test("pesan tidak valid ditolak sebelum sampai ke API", async () => {
  const { api, url } = await start(() => ({}));
  const bad = [{}, { messages: [] }, { messages: [{ role: "system", content: "x" }] }, { messages: [{ role: "user", content: " " }] }];
  for (const body of bad) assert.equal((await post(url, body)).status, 400);
  const huge = { messages: [{ role: "user", content: "x".repeat(5 * 1024 * 1024) }] };
  assert.equal((await post(url, huge).catch(() => ({ status: 413 }))).status, 413);
  assert.equal(api.requests.length, 0);
});

test("berhenti di browser ikut menghentikan permintaan ke API", async () => {
  const { api, url } = await start(() => ({ chunks: Array(100).fill("kata "), delay: 50 }));
  const controller = new AbortController();
  const res = await post(url, hello, {}, controller.signal);
  await res.body.getReader().read();
  controller.abort();
  await new Promise((r) => setTimeout(r, 400));
  assert.equal(api.requests[0].aborted, true);
});

test("menolak jalan tanpa kunci, atau terbuka ke luar tanpa kata sandi", async () => {
  for (const env of [{ ANTHROPIC_API_KEY: "" }, { HOST: "0.0.0.0" }]) {
    const [code] = await once(launch(env), "exit");
    assert.equal(code, 1);
  }
});
