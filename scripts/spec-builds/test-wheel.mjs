// Browser fixture for a full private race. Supplies steering and pedals through the standard Gamepad API.
export function fitTestWheel({ points, length, side, cruisingSpeed }) {
  const clamp = (value, min, max) => Math.max(min, Math.min(max, value));
  const buttons = Array.from({ length: 17 }, () => ({ pressed: false, touched: false, value: 0 }));
  const pad = {
    id: "Local test wheel",
    mapping: "",
    index: 0,
    connected: true,
    axes: [0, 0, 0, 0],
    buttons,
    timestamp: 0,
  };
  const getGamepads = navigator.getGamepads.bind(navigator);
  navigator.getGamepads = () => (window.driveTest ? [pad] : getGamepads());
  const setPedal = (i, value) => {
    buttons[i] = { pressed: value > 0.5, touched: value > 0, value };
  };
  const pointAt = (s) => points[Math.floor(((((s % length) + length) % length) / length) * points.length)];

  // The normal WebRTC pose packet packs the three smaller quaternion components into ten bits each.
  function forward(bits) {
    const q = [0, 0, 0, 0],
      largest = bits >>> 30;
    let shift = 20,
      sum = 0;
    for (let i = 0; i < q.length; i++) {
      if (i === largest) continue;
      q[i] = (((bits >>> shift) & 1023) - 511) / (511 * Math.SQRT2);
      sum += q[i] * q[i];
      shift -= 10;
    }
    q[largest] = Math.sqrt(Math.max(0, 1 - sum));
    return [2 * (q[0] * q[2] + q[3] * q[1]), 1 - 2 * (q[0] * q[0] + q[1] * q[1])];
  }

  const send = RTCDataChannel.prototype.send;
  RTCDataChannel.prototype.send = function (data) {
    if (window.driveTest && data instanceof ArrayBuffer && data.byteLength >= 63) {
      const view = new DataView(data);
      const x = view.getFloat32(16, true),
        z = view.getFloat32(24, true);
      const s = view.getFloat32(56, true),
        speed = view.getUint16(60, true) / 360;
      const [px, pz, tx, tz] = pointAt(s + 12 + speed * 0.22);
      const dx = px - side * tz - x,
        dz = pz + side * tx - z;
      const [fx, fz] = forward(view.getUint32(28, true));
      const angle = Math.atan2(fz * dx - fx * dz, fx * dx + fz * dz);
      pad.axes[0] = clamp(-Math.atan2(6.8 * Math.sin(angle), Math.max(3, Math.hypot(dx, dz))) / 0.38, -1, 1);
      // Look ahead along the authored racing line to brake before the next slow corner.
      let target = cruisingSpeed;
      for (let distance = 0; distance <= 95; distance += 10) {
        const guide = Math.max(10, (pointAt(s + distance)[4] * 0.48) / 3.6);
        target = Math.min(target, Math.sqrt(guide * guide + 11 * distance));
      }
      const delta = target - speed;
      setPedal(7, clamp(0.15 + delta * 0.16, 0, 0.77));
      setPedal(6, clamp(-delta * 0.14, 0, 0.72));
      pad.timestamp = performance.now();
    }
    return send.call(this, data);
  };
}
