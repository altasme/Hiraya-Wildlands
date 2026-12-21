// Beast rig scene checks (asset_spec §3.1, §3.2). Reads Godot's text scene format (.tscn) without Godot.
export interface RigIssue { message: string }

interface Clip { name: string; length: number; loop: boolean; tracks: { type: string; path: string; methods: { method: string; args: unknown[] }[] }[] }

/** [min, max] seconds, whether it loops, and the anim_event name its method track must call (spec §3.2). */
const CLIPS: Record<string, { len: [number, number]; loop: boolean; event?: string; optional?: boolean }> = {
  idle: { len: [2.0, 3.0], loop: true },
  attack: { len: [0.6, 1.0], loop: false, event: "impact" },
  cast: { len: [0.8, 1.2], loop: false, event: "release" },
  hit: { len: [0.3, 0.4], loop: false },
  faint: { len: [0.8, 1.2], loop: false },
  capture: { len: [0.8, 1.2], loop: false },
  victory: { len: [0.1, 10], loop: false, optional: true },
};
const REQUIRED_NODES: [string, string][] = [
  ["Skeleton2D", "Skeleton2D"], ["Skeleton2D/root", "Bone2D"], ["Parts", "Node2D"], ["Markers", "Node2D"],
  ["Markers/fx_hit", "Marker2D"], ["Markers/fx_cast", "Marker2D"], ["Markers/fx_status", "Marker2D"], ["AnimationPlayer", "AnimationPlayer"],
];

const attr = (line: string, key: string): string | null => line.match(new RegExp(`\\b${key}="([^"]*)"`))?.[1] ?? null;

export function checkRig(text: string, beastId: string): RigIssue[] {
  const out: RigIssue[] = [];
  const bad = (message: string) => out.push({ message });
  const blocks = text.split(/\n(?=\[)/);

  // nodes
  const nodes = new Map<string, string>();      // path -> type
  let rootName = "", rootType = "";
  for (const b of blocks) {
    if (!b.startsWith("[node ")) continue;
    const head = b.split("\n")[0]!;
    const name = attr(head, "name") ?? "", type = attr(head, "type") ?? "", parent = attr(head, "parent");
    if (parent === null) { rootName = name; rootType = type; continue; }
    nodes.set(parent === "." ? name : `${parent}/${name}`, type);
    if (/^script = /m.test(b)) bad(`node "${name}" has a script: rigs hold no logic (spec §3.1); ENG attaches the behaviour at load`);
  }
  if (!rootName) { bad("no root node"); return out; }
  if (rootName !== beastId) bad(`root node is "${rootName}", must be the Beast id "${beastId}"`);
  if (rootType !== "Node2D") bad(`root node must be a Node2D, is ${rootType || "untyped"}`);
  if (/^script = /m.test(blocks.find((b) => b.startsWith("[node ") && !attr(b.split("\n")[0]!, "parent")) ?? "")) bad("the root node has a script: rigs hold no logic (spec §3.1)");
  if (/\[ext_resource[^\]]*type="Script"/.test(text)) bad("the scene loads a script: rigs hold no logic (spec §3.1)");
  for (const [path, type] of REQUIRED_NODES) {
    const got = nodes.get(path);
    if (!got) bad(`missing node ${path} (${type})`);
    else if (got !== type) bad(`node ${path} must be a ${type}, is ${got}`);
  }
  if (![...nodes.keys()].some((p) => p.startsWith("Parts/"))) bad("Parts has no children (a rig needs 6-14 parts, spec §3)");
  const partCount = [...nodes.keys()].filter((p) => p.startsWith("Parts/") && !p.slice(6).includes("/")).length;
  if (partCount > 14) bad(`${partCount} parts; the spec allows 6-14`);

  // animations
  const anims = new Map<string, Omit<Clip, "name">>();
  const libs: string[] = [];
  for (const b of blocks) {
    if (b.startsWith('[sub_resource type="AnimationLibrary"')) libs.push(b);
    if (!b.startsWith('[sub_resource type="Animation"')) continue;
    const id = attr(b.split("\n")[0]!, "id")!;
    const tracks: Clip["tracks"] = [];
    for (const m of b.matchAll(/^tracks\/(\d+)\/type = "(\w+)"/gm)) {
      const n = m[1]!;
      const path = b.match(new RegExp(`^tracks/${n}/path = NodePath\\("([^"]*)"\\)`, "m"))?.[1] ?? "";
      const methods = [...(b.match(new RegExp(`^tracks/${n}/keys = \\{[\\s\\S]*?\\n\\}`, "m"))?.[0] ?? "").matchAll(/"args": \[([^\]]*)\],\s*"method": &"(\w+)"/g)]
        .map((k) => ({ method: k[2]!, args: [...k[1]!.matchAll(/"([^"]*)"/g)].map((a) => a[1]!) }));
      tracks.push({ type: m[2]!, path, methods });
    }
    anims.set(id, { length: Number(b.match(/^length = ([\d.]+)/m)?.[1] ?? 1.0), loop: Number(b.match(/^loop_mode = (\d)/m)?.[1] ?? 0) !== 0, tracks });
  }
  const clips: Clip[] = [];
  for (const lib of libs) for (const m of lib.matchAll(/&"(\w+)": SubResource\("([^"]+)"\)/g)) {
    const a = anims.get(m[2]!);
    if (a) clips.push({ name: m[1]!, ...a });
  }
  if (!clips.length) { bad("the AnimationPlayer has no clips"); return out; }
  for (const [name, rule] of Object.entries(CLIPS)) {
    const c = clips.find((x) => x.name === name);
    if (!c) { if (!rule.optional) bad(`missing clip "${name}" (spec §3.2)`); continue; }
    if (c.length < rule.len[0] || c.length > rule.len[1]) bad(`clip "${name}" is ${c.length}s long, must be ${rule.len[0]}-${rule.len[1]}s`);
    if (c.loop !== rule.loop) bad(`clip "${name}" must ${rule.loop ? "loop" : "not loop"}`);
    if (rule.event && !c.tracks.some((t) => t.type === "method" && t.path === "." && t.methods.some((m) => m.method === "anim_event" && m.args[0] === rule.event)))
      bad(`clip "${name}" needs a method track on "." calling anim_event("${rule.event}") at the ${rule.event} frame`);
  }
  for (const c of clips) {
    if (!(c.name in CLIPS)) bad(`unknown clip "${c.name}": clip names are fixed (spec §3.2)`);
    for (const t of c.tracks) if (/^(\.)?:(position|global_position)/.test(t.path)) bad(`clip "${c.name}" moves the root position; lunges must be bone-local (spec §3.2)`);
  }
  return out;
}
