import type { WebGLRenderer } from "three";

type NetworkBytes = { sent: number; received: number };
type NetworkSample = () => Promise<{ bytes: NetworkBytes | null; rtt: number | null }>;
type TimerExtension = { TIME_ELAPSED_EXT: number; GPU_DISJOINT_EXT: number };

/** Created only for ?perf=overlay. Sample GPU work asynchronously and publish UI once a second. */
export class PerformanceOverlay {
  private readonly label = document.createElement("pre");
  private readonly intervals = new Float32Array(240);
  private cursor = 0;
  private count = 0;
  private lastDraw = 0;
  private lastDisplay = 0;
  private pending: WebGLQuery | null = null;
  private active = false;
  private sampleAt = 0;
  private gpuMs: number | null = null;
  private readonly gl: WebGL2RenderingContext;
  private readonly ext: TimerExtension | null;
  private disposed = false;
  private readingNetwork = false;
  private networkText = "";
  private previousBytes: (NetworkBytes & { at: number }) | null = null;
  private readonly priorReset: boolean;
  latest: Record<string, number | string | null> = {};

  constructor(private renderer: WebGLRenderer, parent: HTMLElement, private network: NetworkSample) {
    this.gl = renderer.getContext() as WebGL2RenderingContext;
    this.ext = this.gl.getExtension("EXT_disjoint_timer_query_webgl2");
    this.priorReset = renderer.info.autoReset;
    renderer.info.autoReset = false;
    this.label.setAttribute("aria-label", "Developer performance");
    this.label.style.cssText = "position:absolute;right:8px;bottom:8px;z-index:100;pointer-events:none;background:#080d12e8;color:#def3ed;padding:8px;margin:0;font:11px/1.35 ui-monospace,monospace";
    parent.appendChild(this.label);
  }

  begin(now: number) {
    this.renderer.info.reset();
    const { gl, ext } = this;
    if (!ext) return;
    if (this.pending && gl.getQueryParameter(this.pending, gl.QUERY_RESULT_AVAILABLE)) {
      this.gpuMs = gl.getParameter(ext.GPU_DISJOINT_EXT) ? null : gl.getQueryParameter(this.pending, gl.QUERY_RESULT) / 1e6;
      gl.deleteQuery(this.pending);
      this.pending = null;
    }
    if (!this.pending && now >= this.sampleAt && !gl.getQuery(ext.TIME_ELAPSED_EXT, gl.CURRENT_QUERY)) {
      this.pending = gl.createQuery();
      if (this.pending) {
        gl.beginQuery(ext.TIME_ELAPSED_EXT, this.pending);
        this.active = true;
      }
      this.sampleAt = now + 500;
    }
  }

  end(now: number, drawn: boolean, cpuMs: number, physicsMs: number) {
    if (this.active && this.ext) {
      this.gl.endQuery(this.ext.TIME_ELAPSED_EXT);
      this.active = false;
      if (!drawn) {
        this.gl.deleteQuery(this.pending);
        this.pending = null;
        this.sampleAt = now;
      }
    }
    if (!drawn) return;
    const dt = now - this.lastDraw;
    if (this.lastDraw && dt > 0 && dt < 1000) {
      this.intervals[this.cursor] = dt;
      this.cursor = (this.cursor + 1) % this.intervals.length;
      this.count = Math.min(this.count + 1, this.intervals.length);
    }
    if (dt >= 1000) {
      this.count = 0;
      this.cursor = 0;
    }
    this.lastDraw = now;
    if (now - this.lastDisplay < 1000 || this.count < 2) return;
    this.lastDisplay = now;
    const times = this.intervals.slice(0, this.count).sort();
    const avg = times.reduce((sum, value) => sum + value, 0) / times.length;
    const tail = times.subarray(-Math.ceil(times.length / 100));
    const low = 1000 * tail.length / tail.reduce((sum, value) => sum + value, 0);
    const heap = (performance as Performance & {memory?: {usedJSHeapSize: number}}).memory;
    const info = this.renderer.info;
    const size = this.gl.drawingBufferWidth + "×" + this.gl.drawingBufferHeight;
    this.latest = {
      fps: 1000 / dt,
      averageFps: 1000 / avg,
      onePercentLowFps: low,
      frameMs: dt,
      mainWorkMs: cpuMs,
      gpuMs: this.gpuMs,
      mainPhysicsMs: physicsMs,
      heapBytes: heap?.usedJSHeapSize ?? null,
      drawCalls: info.render.calls,
      triangles: info.render.triangles,
      resolution: size,
    };
    let graph = "";
    for (let i = Math.min(40, this.count); i > 0; i--) {
      const ms = this.intervals[(this.cursor - i + this.intervals.length) % this.intervals.length];
      graph += "▁▂▃▄▅▆▇█"[Math.min(7, Math.floor(ms / 8))];
    }
    this.label.textContent = [
      `${(1000/dt).toFixed(0)} FPS   avg ${(1000/avg).toFixed(0)}   1% low ${low.toFixed(0)}`,
      `${size}   frame ${dt.toFixed(1)} ms   JS ${cpuMs.toFixed(1)} ms`,
      `GPU ${this.gpuMs?.toFixed(1) ?? "—"} ms   main sim ${physicsMs.toFixed(1)} ms`,
      `${info.render.calls} draws   ${Math.round(info.render.triangles/1000)}k triangles`,
      heap ? `JS heap ${Math.round(heap.usedJSHeapSize/1048576)} MiB` : "", this.networkText, graph,
    ].filter(Boolean).join("\n");
    if (!this.readingNetwork) {
      this.readingNetwork = true;
      void this.network().then(({ bytes, rtt }) => {
        if (this.disposed) return;
        const prev = this.previousBytes;
        this.latest.peerRttMs = rtt;
        this.latest.sentKiBPerSecond = null;
        this.latest.receivedKiBPerSecond = null;
        this.networkText = rtt === null ? "" : `Peer RTT ${rtt.toFixed(0)} ms`;
        if (bytes && prev && bytes.sent >= prev.sent && bytes.received >= prev.received && now > prev.at) {
          const factor = 1000 / (now - prev.at) / 1024;
          this.latest.sentKiBPerSecond = (bytes.sent - prev.sent) * factor;
          this.latest.receivedKiBPerSecond = (bytes.received - prev.received) * factor;
          this.networkText += `  RTC ↑${this.latest.sentKiBPerSecond.toFixed(1)} ↓${this.latest.receivedKiBPerSecond.toFixed(1)} KiB/s`;
        }
        this.previousBytes = bytes ? { ...bytes, at: now } : null;
      }).catch(() => {}).finally(() => { this.readingNetwork = false; });
    }
  }

  dispose() {
    this.disposed = true;
    if (this.active && this.ext) this.gl.endQuery(this.ext.TIME_ELAPSED_EXT);
    this.gl.deleteQuery(this.pending);
    this.renderer.info.autoReset = this.priorReset;
    this.label.remove();
  }
}
