// Tiruan API untuk pengujian saja, supaya tes tidak memakai saldo.
import http from "node:http";

export function mockApi(reply) {
  const requests = [];
  const server = http.createServer(async (req, res) => {
    let body = "";
    for await (const chunk of req) body += chunk;
    const request = { headers: req.headers, body: JSON.parse(body), aborted: false };
    requests.push(request);
    const { status = 200, chunks = [], stop = "end_turn", delay = 0 } = reply(request.body);
    if (status !== 200) {
      res.writeHead(status, { "Content-Type": "application/json", "x-should-retry": "false" });
      return res.end(JSON.stringify({ type: "error", error: { type: "api_error", message: "tiruan" } }));
    }
    res.on("close", () => (request.aborted = !res.writableEnded));
    res.writeHead(200, { "Content-Type": "text/event-stream" });
    const send = (data) => res.write(`event: ${data.type}\ndata: ${JSON.stringify(data)}\n\n`);
    send({
      type: "message_start",
      message: {
        id: "msg_1", type: "message", role: "assistant", model: request.body.model, content: [],
        stop_reason: null, stop_sequence: null, usage: { input_tokens: 1, output_tokens: 0 },
      },
    });
    send({ type: "content_block_start", index: 0, content_block: { type: "text", text: "" } });
    for (const text of chunks) {
      if (request.aborted) return;
      send({ type: "content_block_delta", index: 0, delta: { type: "text_delta", text } });
      if (delay) await new Promise((r) => setTimeout(r, delay));
    }
    send({ type: "content_block_stop", index: 0 });
    send({ type: "message_delta", delta: { stop_reason: stop, stop_sequence: null }, usage: { output_tokens: 5 } });
    send({ type: "message_stop" });
    res.end();
  });
  return new Promise((resolve) =>
    server.listen(0, "127.0.0.1", () => resolve({ server, requests, url: `http://127.0.0.1:${server.address().port}` })),
  );
}
