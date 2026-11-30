"use client";
import { useEffect, useRef, useState } from "react";
import * as THREE from "three";
import { sceneColorType } from "@/lib/render/render-target-type";
import { RoomEnvironment } from "three/examples/jsm/environments/RoomEnvironment.js";
import { createF1Car2026, type SimCarRig } from "@/lib/car-builder-2026";
import { LC25_MODEL_URL, LC26_MODEL_URL } from "@/lib/lc26-car-model";
import { carById } from "@/lib/cars/car-registry";
import { vehicleModelSpec } from "@/lib/cars/vehicle-models";
import { staticFloorOf } from "@/lib/render/body-floor";
import { createPortedCarRig } from "@/lib/ported-car-model";
import { loadPlayerSettings } from "@/lib/settings/player-settings";
import { LIVERIES } from "@/lib/track-data";
import type { Paint } from "@/lib/spec-builds/paint";
import { cancelPaint, paintRig } from "@/lib/spec-builds/paint-atlas";

export default function PaintPreview({ design }: { design: Paint }) {
  const mount = useRef<HTMLDivElement>(null);
  const live = useRef<{ rig: SimCarRig; wake: () => void } | null>(null);
  const [error, setError] = useState("");
  useEffect(() => {
    const el = mount.current!;
    const economy = loadPlayerSettings().graphics.detail?.textures === "economy";
    let renderer: THREE.WebGLRenderer;
    try {
      renderer = new THREE.WebGLRenderer({ antialias: !economy, alpha: true, powerPreference: "low-power" });
    } catch {
      setError("3D preview requires WebGL 2.");
      return;
    }
    renderer.setPixelRatio(Math.min(economy ? 1 : 1.5, window.devicePixelRatio));
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.setClearColor(0, 0);
    el.appendChild(renderer.domElement);
    const scene = new THREE.Scene();
    let environment: THREE.WebGLRenderTarget | null = null;
    if (sceneColorType(renderer) === THREE.HalfFloatType) {
      const pmrem = new THREE.PMREMGenerator(renderer);
      const room = new RoomEnvironment();
      environment = pmrem.fromScene(room, 0.04, 0.1, 100, { size: economy ? 64 : 256 });
      scene.environment = environment.texture;
      room.dispose();
      pmrem.dispose();
    } else {
      scene.add(new THREE.HemisphereLight(0xe3edff, 0x66584c, 1.3));
    }
    const light = new THREE.DirectionalLight(0xffedcd, 2.5);
    light.position.set(-3, 6, 5);
    scene.add(light);
    const rim = new THREE.DirectionalLight(0xc3e7ff, 1.7);
    rim.position.set(4, 3, -5);
    scene.add(rim);
    const def = carById(design.car),
      spec = vehicleModelSpec(def.physics);
    const rig = def.modelUrl
      ? createPortedCarRig({
          url: def.modelUrl,
          chassis: spec.rigConfig.chassis,
          floor: staticFloorOf(spec.rigConfig),
          steerLockDeg: 15,
        })
      : createF1Car2026(
          LIVERIES[0],
          "soft",
          design.car === "lc25" ? LC25_MODEL_URL : LC26_MODEL_URL,
          design.car === "lc25" ? { chassis: spec.rigConfig.chassis } : undefined,
        );
    scene.add(rig.root);
    const camera = new THREE.PerspectiveCamera(29, 1, 0.1, 60);
    let angle = -0.72,
      frame = 0,
      alive = true,
      until = 0,
      drag: number | null = null;
    const started = performance.now();
    const centre = new THREE.Vector3(0, 0.55, 0),
      dimensions = new THREE.Vector3(2, 1.3, 5.6);
    const view = new THREE.Vector3(),
      bounds = new THREE.Box3();
    let framed = false,
      oldWidth = 0,
      oldHeight = 0;
    const draw = () => {
      frame = 0;
      if (!alive) return;
      const w = el.clientWidth,
        h = el.clientHeight;
      const ready = !!(rig.getLc26Body() || rig.getCameraAnchors());
      if (ready && !framed) {
        rig.root.updateMatrixWorld(true);
        bounds.setFromObject(rig.root);
        bounds.getCenter(centre);
        bounds.getSize(dimensions);
        framed = true;
      }
      if (w && h) {
        if (oldWidth !== w || oldHeight !== h) {
          renderer.setSize(w, h, false);
          oldWidth = w;
          oldHeight = h;
          camera.aspect = w / h;
          camera.updateProjectionMatrix();
        }
        view.set(Math.sin(angle), 0.34, Math.cos(angle)).normalize();
        const halfWidth =
          (Math.abs(Math.cos(angle)) * dimensions.x + Math.abs(Math.sin(angle)) * dimensions.z) * 0.5;
        const halfDepth =
          (Math.abs(Math.sin(angle)) * dimensions.x + Math.abs(Math.cos(angle)) * dimensions.z) * 0.5;
        const tan = Math.tan(THREE.MathUtils.degToRad(camera.fov / 2));
        const dist =
          halfDepth +
          1.07 * Math.max(halfWidth / (camera.aspect * tan), (dimensions.y * 0.5 + halfDepth * view.y) / tan);
        camera.position.copy(centre).addScaledVector(view, dist);
        camera.lookAt(centre);
        renderer.render(scene, camera);
      }
      if (!ready && performance.now() - started > 25000) {
        setError("The car model could not load.");
        return;
      }
      if (!ready || performance.now() < until) frame = requestAnimationFrame(draw);
    };
    const wake = () => {
      if (!alive) return;
      until = performance.now() + 550;
      if (!frame) frame = requestAnimationFrame(draw);
    };
    live.current = { rig, wake };
    const resize = new ResizeObserver(wake);
    resize.observe(el);
    wake();
    const down = (e: PointerEvent) => {
      drag = e.clientX;
      el.setPointerCapture(e.pointerId);
    };
    const move = (e: PointerEvent) => {
      if (drag !== null) {
        angle -= (e.clientX - drag) * 0.012;
        drag = e.clientX;
        wake();
      }
    };
    const up = () => {
      drag = null;
    };
    const key = (e: KeyboardEvent) => {
      if (e.key === "ArrowLeft" || e.key === "ArrowRight") {
        e.preventDefault();
        angle += e.key === "ArrowLeft" ? -0.28 : 0.28;
        wake();
      }
    };
    el.addEventListener("pointerdown", down);
    el.addEventListener("pointermove", move);
    el.addEventListener("pointerup", up);
    el.addEventListener("pointercancel", up);
    el.addEventListener("keydown", key);
    return () => {
      alive = false;
      live.current = null;
      cancelAnimationFrame(frame);
      resize.disconnect();
      el.removeEventListener("pointerdown", down);
      el.removeEventListener("pointermove", move);
      el.removeEventListener("pointerup", up);
      el.removeEventListener("pointercancel", up);
      el.removeEventListener("keydown", key);
      cancelPaint(rig);
      rig.dispose();
      environment?.dispose();
      renderer.dispose();
      renderer.forceContextLoss();
      renderer.domElement.remove();
    };
  }, [design.car]);
  useEffect(() => {
    const target = live.current;
    if (!target) return;
    const timer = window.setTimeout(() => {
      void paintRig(target.rig, design, LIVERIES[0])
        .then(target.wake)
        .catch(() => setError("The artwork could not be decoded."));
    }, 100);
    return () => window.clearTimeout(timer);
  }, [design]);
  return (
    <div
      className="sp-preview"
      ref={mount}
      tabIndex={0}
      aria-label="3D car preview. Drag or use the arrow keys to rotate."
    >
      {error && <span role="alert">{error}</span>}
    </div>
  );
}
