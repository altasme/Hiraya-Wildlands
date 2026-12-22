// @hiraya/core — the one rules implementation (TECHNICAL_ARCHITECTURE §1, §5).
// Pure and deterministic: no IO, no clock, no Math.random, integer math only.
export * from "./combat/index.ts";
export * from "./encounter/index.ts";
export * from "./progression/index.ts";

export * as world from "./world/index.ts";   // namespaced: its Rect/inRect would clash with encounter/
