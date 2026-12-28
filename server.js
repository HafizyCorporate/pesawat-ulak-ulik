import http from "node:http";
import { readFile } from "node:fs/promises";
import { existsSync } from "node:fs";
import { createHash, timingSafeEqual } from "node:crypto";
import { fileURLToPath } from "node:url";
import Anthropic from "@anthropic-ai/sdk";

const root = fileURLToPath(new URL(".", import.meta.url));
if (existsSync(root + ".env")) process.loadEnvFile(root + ".env");

const HOST = process.env.HOST || "127.0.0.1";
const PORT = Number(process.env.PORT || 3000);
const MODEL = process.env.MODEL || "claude-opus-5-6";
const PASSWORD = process.env.APP_PASSWORD || "";
const MAX_BODY = 4 * 1024 * 1024;

if (!process.env.ANTHROPIC_API_KEY) {
  console.error("ANTHROPIC_API_KEY belum diisi. Salin .env.example jadi .env, lalu isi kuncinya.");
  process.exit(1);
}
// Tanpa kata sandi, siapa pun yang bisa membuka alamatnya bisa memakai saldo API pemilik.
if (!PASSWORD && !["127.0.0.1", "localhost", "::1"].includes(HOST)) {
  console.error("HOST dibuka ke luar, jadi APP_PASSWORD wajib diisi supaya kuncimu tidak dipakai orang lain.");
  process.exit(1);
}

const client = new Anthropic();

const files = {
  "/": ["public/index.html", "text/html; charset=utf-8"],
  "/app.js": ["public/app.js", "text/javascript; charset=utf-8"],
  "/style.css": ["public/style.css", "text/css; charset=utf-8"],
  "/icon.svg": ["public/icon.svg", "image/svg+xml"],
  "/manifest.webmanifest": ["public/manifest.webmanifest", "application/manifest+json"],
  "/vendor/marked.js": ["node_modules/marked/lib/marked.esm.js", "text/javascript; charset=utf-8"],
  "/vendor/purify.js": ["node_modules/dompurify/dist/purify.es.mjs", "text/javascript; charset=utf-8"],
};

function systemPrompt() {
  const today = new Date().toLocaleDateString("id-ID", { dateStyle: "full", timeZone: "Asia/Jakarta" });
  return `Kamu asisten tanya jawab di aplikasi bernama Ulak-Ulik. Jawab dalam bahasa yang dipakai pengguna, dengan gaya yang mengikuti gaya mereka: santai kalau mereka santai, formal kalau mereka formal.

Mulai dari jawabannya, lalu penjelasan seperlunya. Pertanyaan pendek cukup dijawab pendek. Kalau tidak tahu atau tidak yakin, katakan terus terang. Kamu tidak punya akses internet, jadi untuk berita, harga, atau hal lain yang cepat berubah, beri tahu bahwa informasimu bisa sudah usang.

Hari ini ${today}.`;
}

function samePassword(given) {
  const hash = (s) => createHash("sha256").update(s).digest();
  return timingSafeEqual(hash(given), hash(PASSWORD));
}

function sendJson(res, status, data) {
  res.writeHead(status, { "Content-Type": "application/json; charset=utf-8" });
  res.end(JSON.stringify(data));
}

async function readBody(req) {
  const chunks = [];
  let size = 0;
  for await (const chunk of req) {
    size += chunk.length;
    if (size > MAX_BODY) return null;
    chunks.push(chunk);
  }
  return Buffer.concat(chunks).toString("utf8");
}

function parseMessages(body) {
  let data;
  try {
    data = JSON.parse(body);
  } catch {
    return null;
  }
  const list = data?.messages;
  if (!Array.isArray(list) || list.length === 0) return null;
  const valid = list.every(
    (m) => (m?.role === "user" || m?.role === "assistant") && typeof m.content === "string" && m.content.trim(),
  );
  if (!valid || list[0].role !== "user" || list.at(-1).role !== "user") return null;
  return list.map(({ role, content }) => ({ role, content }));
}

function explain(err) {
  if (err instanceof Anthropic.AuthenticationError) return "Kunci API ditolak. Cek lagi ANTHROPIC_API_KEY di file .env.";
  if (err instanceof Anthropic.PaymentRequiredError || (err instanceof Anthropic.APIError && err.type === "billing_error"))
    return "Saldo API bermasalah. Cek tagihan di platform.claude.com.";
  if (err instanceof Anthropic.PermissionDeniedError) return "Kunci API ini tidak punya izin untuk permintaan tersebut.";
  if (err instanceof Anthropic.NotFoundError) return `Model "${MODEL}" tidak ditemukan. Cek MODEL di file .env.`;
  if (err instanceof Anthropic.RateLimitError) return "Terlalu banyak permintaan. Tunggu sebentar, lalu coba lagi.";
  if (err instanceof Anthropic.BadRequestError) return `Permintaan ditolak: ${err.error?.error?.message ?? err.message}`;
  if (err instanceof Anthropic.InternalServerError) return "Server AI sedang sibuk atau bermasalah. Coba lagi sebentar lagi.";
  if (err instanceof Anthropic.APIConnectionError) return "Tidak bisa terhubung ke server AI. Cek koneksi internet.";
  return "Jawaban terputus. Coba lagi.";
}

async function chat(req, res) {
  if (!req.headers["content-type"]?.startsWith("application/json")) return sendJson(res, 415, { error: "Harus JSON." });
  const tooBig = Number(req.headers["content-length"]) > MAX_BODY;
  const body = tooBig ? null : await readBody(req);
  if (body === null) return sendJson(res, 413, { error: "Obrolan ini sudah terlalu panjang. Mulai obrolan baru." });
  const messages = parseMessages(body);
  if (!messages) return sendJson(res, 400, { error: "Isi pesan tidak valid." });

  // Kalau model utama menolak, API mencoba model cadangan. Haiku tidak mendukung ini.
  const fallback = MODEL.startsWith("claude-haiku")
    ? {}
    : { betas: ["server-side-fallback-2026-07-01"], fallbacks: "default" };

  const stream = client.beta.messages.stream({
    model: MODEL,
    max_tokens: 64000,
    system: systemPrompt(),
    output_config: { effort: "medium" },
    cache_control: { type: "ephemeral" },
    messages,
    ...fallback,
  });
  // Tombol Berhenti atau tab ditutup: hentikan juga di sisi API supaya tidak terus ditagih.
  res.on("close", () => stream.abort());

  res.writeHead(200, {
    "Content-Type": "application/x-ndjson; charset=utf-8",
    "Cache-Control": "no-store",
    "X-Accel-Buffering": "no",
  });
  res.flushHeaders();
  const write = (data) => res.writable && res.write(JSON.stringify(data) + "\n");

  try {
    stream.on("text", (text) => write({ text }));
    const final = await stream.finalMessage();
    write({ done: true, stop: final.stop_reason });
  } catch (err) {
    if (!(err instanceof Anthropic.APIUserAbortError)) {
      console.error(err);
      write({ error: explain(err) });
    }
  }
  res.end();
}

const server = http.createServer(async (req, res) => {
  res.setHeader("X-Content-Type-Options", "nosniff");
  res.setHeader("Referrer-Policy", "no-referrer");
  res.setHeader(
    "Content-Security-Policy",
    "default-src 'self'; img-src 'self' data:; frame-ancestors 'none'; base-uri 'none'; form-action 'self'",
  );
  try {
    const path = new URL(req.url, "http://localhost").pathname;

    if (path.startsWith("/api/")) {
      if (PASSWORD && !samePassword(decodeURIComponent(req.headers["x-app-password"] || ""))) {
        await new Promise((r) => setTimeout(r, 1000)); // perlambat tebak-tebakan
        return sendJson(res, 401, { error: "Kata sandi salah." });
      }
      if (path === "/api/check" && req.method === "GET") return sendJson(res, 200, { ok: true });
      if (path === "/api/chat" && req.method === "POST") return await chat(req, res);
      return sendJson(res, 404, { error: "Tidak ada." });
    }

    const file = files[path];
    if (!file || req.method !== "GET") return sendJson(res, 404, { error: "Tidak ada." });
    const content = await readFile(root + file[0]);
    res.writeHead(200, { "Content-Type": file[1], "Cache-Control": "no-cache" });
    res.end(content);
  } catch (err) {
    console.error(err);
    if (!res.headersSent) sendJson(res, 500, { error: "Ada masalah di server." });
    else res.end();
  }
});

server.listen(PORT, HOST, () => {
  console.log(`Ulak-Ulik jalan di http://${HOST === "0.0.0.0" ? "localhost" : HOST}:${server.address().port} (model: ${MODEL})`);
});
