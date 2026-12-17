// ${{ values.name }} (${{ values.component_type }}) scaffolded from the golden path. Health, readiness and
// Prometheus metrics come wired in, so the service is observable the moment it deploys.
import { createServer } from "node:http";
const started = Date.now();
let requests = 0;
createServer((req, res) => {
  if (req.url === "/healthz" || req.url === "/readyz") {
    res.writeHead(200, { "content-type": "application/json" });
    return res.end(JSON.stringify({ status: "ok", uptime_s: Math.floor((Date.now() - started) / 1000) }));
  }
  if (req.url === "/metrics") {
    res.writeHead(200, { "content-type": "text/plain" });
    return res.end(`# TYPE app_requests_total counter\napp_requests_total ${requests}\n`);
  }
  requests++;
  res.writeHead(200, { "content-type": "application/json" });
  res.end(JSON.stringify({ service: "${{ values.name }}", type: "${{ values.component_type }}" }));
}).listen(Number(process.env.PORT || 8080), "0.0.0.0");
