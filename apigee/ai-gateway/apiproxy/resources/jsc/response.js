var r = JSON.parse(context.getVariable("response.content"));
context.setVariable("response.content", JSON.stringify({
  answer: r.text,
  meta: { provider: r.provider, model: r.model, requestId: r.request_id, latencyMs: r.latency_ms }
}));
