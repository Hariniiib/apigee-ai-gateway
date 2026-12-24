var b = null;
try { b = JSON.parse(context.getVariable("request.content")); } catch (e) {}
if (!b || typeof b.question !== "string" || !b.question.trim() || b.question.length > 4000) {
  context.setVariable("input.invalid", true);
} else {
  context.setVariable("request.content", JSON.stringify({ prompt: b.question, provider: b.model || "mock" }));
}
