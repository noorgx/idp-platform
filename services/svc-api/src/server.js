// Sample API from the golden-path template: health, readiness, Prometheus metrics, one business route.
import Fastify from "fastify";

const app = Fastify({ logger: true });
const started = Date.now();
let requests = 0;

app.get("/healthz", async () => ({ status: "ok" }));
app.get("/readyz", async () => ({ status: "ready", uptime_s: Math.floor((Date.now() - started) / 1000) }));

app.get("/api/widgets", async () => {
  requests++;
  return { widgets: [{ id: 1, name: "alpha" }, { id: 2, name: "beta" }] };
});

app.get("/metrics", async (_req, reply) => {
  reply.type("text/plain");
  return `# HELP app_requests_total Total business requests\n# TYPE app_requests_total counter\napp_requests_total ${requests}\n`;
});

const port = Number(process.env.PORT || 8080);
app.listen({ host: "0.0.0.0", port }).catch((e) => {
  app.log.error(e);
  process.exit(1);
});
