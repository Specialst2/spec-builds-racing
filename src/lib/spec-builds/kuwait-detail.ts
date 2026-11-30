import { Box3, InstancedMesh, Mesh, Object3D, Vector3 } from "three";

// Distant grandstand colour is built into the underlying bowl. The canopy, garages, racing surface,
// race markings, all signals and barriers stay visible at the original distance in every profile.
const trim = /^(?:Stairwell (?:landings|stringers|handrails)|Roof braces|Canopy downlights|Control glazing frames|Paddock service bay markings|Garage (?:shutters|frames)|Rear mashrabiya|Date palm leaflets)$/i;
const seats = /^Seats [0-9]+(?: [0-9]+)?$/;

export function kuwaitDetail(root: Object3D) {
  const pieces: { mesh: Mesh; box: Box3; near: number; far: number }[] = [];
  root.updateWorldMatrix(true, true);
  root.traverse((obj) => {
    const mesh = obj as Mesh;
    if (!mesh.isMesh || !mesh.visible) return;
    const name = mesh.name.replace(/_/g, " ");
    const seat = seats.test(name);
    if (!seat && !trim.test(name)) return;
    const instanced = mesh as InstancedMesh;
    if (instanced.isInstancedMesh && !instanced.boundingBox) instanced.computeBoundingBox();
    if (!mesh.geometry.boundingBox) mesh.geometry.computeBoundingBox();
    const local = instanced.isInstancedMesh ? instanced.boundingBox : mesh.geometry.boundingBox;
    if (local) pieces.push({ mesh, box: local.clone().applyMatrix4(mesh.matrixWorld), near: seat ? 115 : 160, far: seat ? 550 : 750 });
  });
  let nextMs = -Infinity;
  let wasStereo = false;
  return (position: Vector3, nowMs: number, short: boolean, stereo = false) => {
    if (nowMs < nextMs && stereo === wasStereo) return;
    wasStereo = stereo;
    nextMs = nowMs + 125;
    for (const { mesh, box, near, far } of pieces) {
      const distance = short ? near : far;
      // Hysteresis avoids flicker at the threshold in trackside and replay views.
      mesh.visible = stereo || box.distanceToPoint(position) < distance * (mesh.visible ? 1.06 : 1);
    }
  };
}
