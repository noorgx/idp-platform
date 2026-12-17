// Sample worker from the golden-path template: processes a work loop, exposes health and metrics. The
// health server lets Kubernetes probe a process that has no inbound traffic of its own.
import { createServer } from "node:http";

let processed = 0;
const started = Date.now();

setInterval(() => {
  // Stand-in for consuming a queue message.
  processed++;
}, 1000);

createServer((req, res) => {
  if (req.url === "/metrics") {
    res.writeHead(200, { "content-type": "text/plain" });
    return res.end(`# TYPE worker_processed_total counter\nworker_processed_total ${processed}\n`);
  }
  res.writeHead(200, { "content-type": "application/json" });
  res.end(JSON.stringify({ status: "ok", processed, uptime_s: Math.floor((Date.now() - started) / 1000) }));
}).listen(Number(process.env.PORT || 8080), "0.0.0.0");
