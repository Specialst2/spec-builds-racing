import catalogue from "./expansion.json";

export type ExpansionCarId = `sb-${string}`;
const cars = new Set<string>(catalogue.cars);
export function isExpansionCar(id: unknown): id is ExpansionCarId {
  return typeof id === "string" && cars.has(id);
}

export const expansionCarId = (id: unknown) => isExpansionCar(id) ? id : undefined;
