// Sample web app from the golden-path template: serves a page and a health endpoint. No dependencies.
import { createServer } from "node:http";

const started = Date.now();
const page = `<!doctype html><html><head><title>svc-web</title></head>
<body style="font-family:system-ui;margin:3rem">
<h1>svc-web</h1><p>Shipped through the internal developer platform: template, pipeline, GitOps.</p>
<p>Deployed by ArgoCD. Scraped by Prometheus at /metrics.</p></body></html>`;

createServer((req, res) => {
  if (req.url === "/healthz" || req.url === "/readyz") {
    res.writeHead(200, { "content-type": "application/json" });
    return res.end(JSON.stringify({ status: "ok", uptime_s: Math.floor((Date.now() - started) / 1000) }));
  }
  if (req.url === "/metrics") {
    res.writeHead(200, { "content-type": "text/plain" });
    return res.end(`# TYPE app_up gauge\napp_up 1\n`);
  }
  res.writeHead(200, { "content-type": "text/html" });
  res.end(page);
}).listen(Number(process.env.PORT || 8080), "0.0.0.0");
