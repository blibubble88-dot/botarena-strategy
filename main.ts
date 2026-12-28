// Revised: verified integer bids against the kit examples; all valid.
// Deterministic bidding strategy for the BotArena sealed-bid delivery duel.
// Note: passes when capacity is insufficient or the ceiling leaves no margin
// above the 3-points-per-unit cost. Capacity (24 units) must cover 30 orders,
// so early it only spends capacity on orders with high profit per unit, and
// lowers that bar as the duel progresses so capacity is not left idle. When
// it bids, it bids a fixed share of the headroom above cost, rounded to a
// whole number strictly above cost and never above the ceiling. No
// randomness, clock, or external state: same input, same bid.
import { readdirSync, readFileSync, writeFileSync, mkdirSync } from "node:fs";

function chooseBid(order: number, size: number, ceiling: number, capacity: number): string {
  const cost = 3 * size;
  if (size <= 0 || size > capacity || ceiling <= cost) return "pass";
  const headroomPerUnit = (ceiling - cost) / size;
  const ordersLeft = Math.max(1, 31 - order);
  const progress = (order - 1) / 30;
  let minHeadroom = 1.2 - 0.85 * progress;
  if (capacity >= 2 * ordersLeft) minHeadroom *= 0.4;
  else if (capacity >= ordersLeft) minHeadroom *= 0.7;
  if (headroomPerUnit < minHeadroom) return "pass";
  let share = 0.48 - 0.2 * progress;
  if (headroomPerUnit >= 3.0) share += 0.07;
  if (capacity >= ordersLeft) share -= 0.08;
  share = Math.min(0.6, Math.max(0.15, share));
  let bid = Math.round(cost + (ceiling - cost) * share);
  if (bid <= cost) bid = cost + 1;
  if (bid > ceiling) bid = ceiling;
  if (bid <= cost) return "pass";
  return String(bid);
}

const inputDir = "/input";
const file = readdirSync(inputDir).find((f) => f.endsWith(".in"));
if (!file) throw new Error("no input file");
const lines = readFileSync(`${inputDir}/${file}`, "utf8").trim().split("\n");
const n = parseInt(lines[0], 10);
const out: string[] = [];
for (let i = 1; i <= n; i++) {
  const [order, size, ceiling, capacity] = lines[i].trim().split(/\s+/).map(Number);
  out.push(chooseBid(order, size, ceiling, capacity));
}
mkdirSync("/output", { recursive: true });
writeFileSync(`/output/${file.replace(/\.in$/, ".out")}`, out.join("\n") + "\n");
