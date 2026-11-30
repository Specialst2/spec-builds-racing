import { HalfFloatType, UnsignedByteType, type WebGLRenderer } from "three";

/** WebGL2 guarantees RGBA8 attachments. Rendering to RGBA16F needs an optional driver extension. */
export function sceneColorType(renderer: WebGLRenderer) {
  return renderer.extensions.has("EXT_color_buffer_float") || renderer.extensions.has("EXT_color_buffer_half_float")
    ? HalfFloatType : UnsignedByteType;
}
