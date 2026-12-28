import { marked } from "/vendor/marked.js";
import DOMPurify from "/vendor/purify.js";

const $ = (id) => document.getElementById(id);
const STORE = "ulak-ulik:chats";
const PASS = "ulak-ulik:password";

let chats = load();
let current = null; // obrolan yang sedang dibuka; null = obrolan baru
let running = null; // { chat, reply, controller } selama jawaban mengalir

marked.use({ gfm: true, breaks: true });
DOMPurify.addHook("afterSanitizeAttributes", (node) => {
  if (node.tagName === "A") {
    node.setAttribute("target", "_blank");
    node.setAttribute("rel", "noopener noreferrer");
  }
});

function load() {
  try {
    return JSON.parse(localStorage.getItem(STORE)) || [];
  } catch {
    return [];
  }
}

function save() {
  try {
    localStorage.setItem(STORE, JSON.stringify(chats));
  } catch {
    alert("Penyimpanan perangkat penuh. Hapus beberapa obrolan lama supaya obrolan ini tersimpan.");
  }
}

function el(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text) node.textContent = text;
  return node;
}

function button(text, onClick, className) {
  const node = el("button", className, text);
  node.type = "button";
  node.addEventListener("click", onClick);
  return node;
}

/* ---------- Tampilan ---------- */

function renderList() {
  $("chat-list").replaceChildren(
    ...chats.map((chat) => {
      const item = el("li", chat === current ? "active" : "");
      const remove = button("×", () => removeChat(chat), "remove");
      remove.setAttribute("aria-label", `Hapus obrolan ${chat.title}`);
      item.append(button(chat.title, () => openChat(chat), "open"), remove);
      return item;
    }),
  );
}

function fillReply(node, message, isLast) {
  const live = running?.reply === message;
  const body = el("div", "body");
  if (message.content) {
    body.innerHTML = DOMPurify.sanitize(marked.parse(message.content), { FORBID_TAGS: ["img", "style", "form", "input", "button"] });
  } else if (live) {
    body.append(el("p", "thinking", "Sedang berpikir"));
  }
  node.replaceChildren(body);
  if (message.note) node.append(el("p", message.failed ? "status error" : "status", message.note));
  if (live) return;

  const actions = el("div", "actions");
  if (message.content) {
    const copy = button("Salin", async () => {
      try {
        await navigator.clipboard.writeText(message.content);
        copy.textContent = "Tersalin";
      } catch {
        copy.textContent = "Gagal menyalin";
      }
      setTimeout(() => (copy.textContent = "Salin"), 1500);
    });
    actions.append(copy);
  }
  if (isLast && !running) actions.append(button("Ulangi", retry));
  node.append(actions);
}

function render() {
  const messages = current?.messages ?? [];
  $("title").textContent = current?.title ?? "Obrolan baru";
  $("empty").hidden = messages.length > 0;
  $("messages").replaceChildren(
    ...messages.map((message, i) => {
      if (message.role === "user") return el("div", "user", message.content);
      const node = el("article", "assistant");
      fillReply(node, message, i === messages.length - 1);
      return node;
    }),
  );
  renderList();
  updateSend();
}

function updateSend() {
  $("send").textContent = running ? "Berhenti" : "Kirim";
  $("send").disabled = !running && !$("input").value.trim();
}

function fitInput() {
  const input = $("input");
  input.style.height = "auto";
  input.style.height = Math.min(input.scrollHeight, 200) + "px";
}

const toBottom = () => ($("scroll").scrollTop = $("scroll").scrollHeight);

let frame = 0;
function drawLive() {
  if (frame) return;
  frame = requestAnimationFrame(() => {
    frame = 0;
    if (!running || running.chat !== current) return;
    const box = $("scroll");
    const following = box.scrollHeight - box.scrollTop - box.clientHeight < 80;
    fillReply($("messages").lastElementChild, running.reply, true);
    if (following) toBottom();
  });
}

function setMenu(open) {
  document.body.classList.toggle("menu-open", open);
  $("scrim").hidden = !open;
  $("menu").setAttribute("aria-expanded", String(open));
}

/* ---------- Obrolan ---------- */

function openChat(chat) {
  current = chat;
  setMenu(false);
  render();
  toBottom();
}

function removeChat(chat) {
  if (!confirm(`Hapus obrolan "${chat.title}"?`)) return;
  if (running?.chat === chat) running.controller.abort();
  chats = chats.filter((c) => c !== chat);
  if (current === chat) current = null;
  save();
  render();
}

function ask(text) {
  if (running) return;
  if (!current) {
    const line = text.replace(/\s+/g, " ");
    current = { title: line.length > 48 ? line.slice(0, 47) + "…" : line, messages: [] };
  }
  current.messages.push({ role: "user", content: text });
  answer(current);
}

function retry() {
  if (running) return;
  current.messages.pop();
  answer(current);
}

async function answer(chat) {
  // Jawaban kosong (gagal atau dihentikan) tidak ikut dikirim.
  const history = chat.messages.filter((m) => m.content).map(({ role, content }) => ({ role, content }));
  const reply = { role: "assistant", content: "" };
  const controller = new AbortController();
  chat.messages.push(reply);
  chats = [chat, ...chats.filter((c) => c !== chat)];
  running = { chat, reply, controller };
  save();
  render();
  toBottom();

  try {
    const res = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json", ...authHeader() },
      body: JSON.stringify({ messages: history }),
      signal: controller.signal,
    });
    if (!res.ok) {
      if (res.status === 401) login();
      throw new Error((await res.json()).error);
    }
    let finished = false;
    for await (const event of lines(res.body)) {
      if (event.text) reply.content += event.text;
      if (event.error) throw new Error(event.error);
      if (event.done) {
        finished = true;
        if (event.stop === "refusal") reply.note = "AI tidak bisa menjawab permintaan ini. Coba ubah pertanyaannya.";
        else if (event.stop === "max_tokens") reply.note = "Jawaban terpotong karena terlalu panjang.";
      }
      drawLive();
    }
    if (!finished) throw new Error("Jawaban terputus. Coba lagi.");
  } catch (err) {
    if (controller.signal.aborted) {
      reply.note = "Dihentikan.";
    } else {
      reply.failed = true;
      reply.note = err instanceof TypeError ? "Tidak bisa terhubung ke server aplikasi." : err.message;
    }
  }

  running = null;
  if (chats.includes(chat)) save();
  if (chat === current) {
    const box = $("scroll");
    const following = box.scrollHeight - box.scrollTop - box.clientHeight < 80;
    render();
    if (following) toBottom();
  } else {
    render();
  }
}

async function* lines(body) {
  const reader = body.pipeThrough(new TextDecoderStream()).getReader();
  let buffer = "";
  for (;;) {
    const { done, value } = await reader.read();
    if (done) return;
    buffer += value;
    const parts = buffer.split("\n");
    buffer = parts.pop();
    for (const part of parts) if (part) yield JSON.parse(part);
  }
}

/* ---------- Kata sandi ---------- */

function authHeader() {
  const password = localStorage.getItem(PASS);
  return password ? { "X-App-Password": encodeURIComponent(password) } : {};
}

function login() {
  $("login-error").textContent = "";
  $("password").value = "";
  if (!$("login").open) $("login").showModal();
}

const checkPassword = () => fetch("/api/check", { headers: authHeader() });

$("login").addEventListener("cancel", (e) => e.preventDefault());
$("login").querySelector("form").addEventListener("submit", async (e) => {
  e.preventDefault();
  localStorage.setItem(PASS, $("password").value);
  try {
    const res = await checkPassword();
    if (res.ok) return $("login").close();
    localStorage.removeItem(PASS);
    $("login-error").textContent = (await res.json()).error;
  } catch {
    $("login-error").textContent = "Tidak bisa terhubung ke server aplikasi.";
  }
});

/* ---------- Tombol ---------- */

$("composer").addEventListener("submit", (e) => {
  e.preventDefault();
  if (running) return running.controller.abort();
  const text = $("input").value.trim();
  if (!text) return;
  $("input").value = "";
  fitInput();
  ask(text);
});

const touch = matchMedia("(pointer: coarse)");
$("input").addEventListener("input", () => {
  fitInput();
  updateSend();
});
$("input").addEventListener("keydown", (e) => {
  // Di HP, Enter membuat baris baru; kirim lewat tombol.
  if (e.key !== "Enter" || e.shiftKey || e.isComposing || touch.matches) return;
  e.preventDefault();
  if (!running) $("composer").requestSubmit();
});
$("ideas").addEventListener("click", (e) => {
  if (e.target.matches("button")) ask(e.target.textContent);
});
$("new-chat").addEventListener("click", () => {
  current = null;
  setMenu(false);
  render();
  $("input").focus();
});
$("menu").addEventListener("click", () => setMenu(true));
$("scrim").addEventListener("click", () => setMenu(false));
document.addEventListener("keydown", (e) => e.key === "Escape" && setMenu(false));

render();
checkPassword().then((res) => res.status === 401 && login(), () => {});
