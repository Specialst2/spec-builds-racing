import { isStudioCar, parsePaint, type Paint, type StudioCar } from "./paint";

const key = "spec-builds.liveries.v1";
type Collection = { designs: Paint[]; active: Partial<Record<StudioCar, string>> };
const empty: Collection = { designs: [], active: {} };
let library: Collection = empty;
let hydrated = false;
const listeners = new Set<() => void>();
function read() {
  try {
    const raw = JSON.parse(localStorage.getItem(key) ?? "{}");
    const designs = (Array.isArray(raw?.designs) ? raw.designs.slice(0, 24).map(parsePaint) : []).filter(
      (x: Paint | null): x is Paint => !!x,
    );
    const active = Object.fromEntries(
      designs.filter((d: Paint) => raw.active?.[d.car] === d.id).map((d: Paint) => [d.car, d.id]),
    );
    library = { designs, active };
  } catch {
    library = empty;
  }
}
export function collection(): Collection {
  if (!hydrated && typeof window !== "undefined") {
    hydrated = true;
    read();
    window.addEventListener("storage", (e) => {
      if (e.key === key || e.key === null) {
        read();
        listeners.forEach((fn) => fn());
      }
    });
  }
  return library;
}
export const subscribePaint = (fn: () => void) => {
  collection();
  listeners.add(fn);
  return () => {
    listeners.delete(fn);
  };
};
export const activePaint = (car: string): Paint | null => {
  const lib = collection();
  return isStudioCar(car) ? (lib.designs.find((d) => d.car === car && d.id === lib.active[car]) ?? null) : null;
};
function write(next: Collection) {
  try {
    localStorage.setItem(key, JSON.stringify(next));
  } catch {
    throw new Error("Your browser could not save this livery. Export it to keep a copy.");
  }
  library = next;
  listeners.forEach((fn) => fn());
}
export function savePaint(input: Paint) {
  const p = parsePaint(input);
  if (!p) throw new Error("Enter a design name and a racing number between 0 and 999.");
  const prev = collection(),
    designs = prev.designs.filter((d) => d.id !== p.id);
  if (designs.length >= 24)
    throw new Error("Your garage holds 24 designs. Export and delete one to make room.");
  write({ designs: [...designs, p], active: { ...prev.active, [p.car]: p.id } });
}
export function factoryPaint(car: string) {
  if (!isStudioCar(car) || !activePaint(car)) return;
  const prev = collection(),
    active = { ...prev.active };
  delete active[car];
  write({ ...prev, active });
}
export function deletePaint(id: string) {
  const prev = collection();
  write({
    designs: prev.designs.filter((d) => d.id !== id),
    active: Object.fromEntries(Object.entries(prev.active).filter(([, v]) => v !== id)),
  });
}
