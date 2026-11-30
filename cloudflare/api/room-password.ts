// Only the verifier is stored. Passwords travel in the WebSocket opening handshake, outside the invite URL.
export type RoomVerifier = { salt: string; hash: string };
const hex = (buffer: ArrayBufferLike) =>
  Array.from(new Uint8Array(buffer), (n) => n.toString(16).padStart(2, "0")).join("");
export function handshakePassword(header: string | null): string | null {
  const options = (header ?? "").split(",").map((x) => x.trim());
  const token = options.find((x) => x.startsWith("pw."));
  if (!token) return "";
  if (!options.includes("lc-room-v1") || !/^pw\.[A-Za-z0-9_-]{1,128}$/.test(token)) return null;
  try {
    return new TextDecoder("utf-8", { fatal: true }).decode(
      Uint8Array.from(atob(token.slice(3).replace(/-/g, "+").replace(/_/g, "/")), (c) => c.charCodeAt(0)),
    );
  } catch {
    return null;
  }
}
export async function verifier(
  password: string,
  salt = hex(crypto.getRandomValues(new Uint8Array(16)).buffer),
): Promise<RoomVerifier> {
  const key = await crypto.subtle.importKey("raw", new TextEncoder().encode(password), "PBKDF2", false, [
    "deriveBits",
  ]);
  const hash = await crypto.subtle.deriveBits(
    { name: "PBKDF2", hash: "SHA-256", salt: new TextEncoder().encode(salt), iterations: 100000 },
    key,
    256,
  );
  return { salt, hash: hex(hash) };
}
export async function matchesPassword(password: string, saved: RoomVerifier) {
  if (!password) return false;
  const actual = (await verifier(password, saved.salt)).hash;
  let different = 0;
  for (let i = 0; i < actual.length; i++) different |= actual.charCodeAt(i) ^ saved.hash.charCodeAt(i);
  return different === 0;
}
