import type { Paint } from "./paint";
export type Appearance = { design: Paint | null; car: string; skin: string };
type Remote = Appearance & { revision: number };
const remote = new Map<string, Remote>();
let generation = 0;
export function rememberPaint(id: string, appearance: Appearance) {
  if (remote.size >= 32 && !remote.has(id)) remote.delete(remote.keys().next().value!);
  remote.set(id, { ...appearance, revision: ++generation });
}
export const peerPaint = (id: string) => remote.get(id);
export const forgetPaint = (id?: string) => {
  if (id) remote.delete(id);
  else remote.clear();
};
