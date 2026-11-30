import type { Env } from "./api/types";
export { RoomServer } from "./api/room";

// The hosted and local friends editions share the same private-room signalling service.
export default {
  async fetch(request: Request, env: Env): Promise<Response> {
    const url = new URL(request.url);
    if (url.pathname === "/api/config")
      return Response.json(
        { rooms: true, races: false, board: false },
        { headers: { "Cache-Control": "no-store" } },
      );
    const code = /^\/api\/rooms\/([A-Z0-9]{3,6})$/.exec(url.pathname)?.[1];
    if (code && env.ROOMS) {
      if (request.headers.get("Origin") !== url.origin)
        return new Response("Room origin mismatch", { status: 403 });
      if (url.searchParams.has("public") || url.searchParams.get("kind") === "public")
        return new Response("Private rooms only", { status: 400 });
      return env.ROOMS.get(env.ROOMS.idFromName(code)).fetch(request);
    }
    if (url.pathname.startsWith("/api/")) return new Response("Feature unavailable", { status: 404 });
    return env.ASSETS.fetch(request);
  },
};
