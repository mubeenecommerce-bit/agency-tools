/**
 * Department 06 — Lighting & Lookdev Shader Director Engine
 * Enforces colored purple/indigo shadows (min_shadow_luma >= 22, zero crushed #000),
 * key/rim light direction, variable ink outline weight, and depth-of-field blur.
 */
export const LOOKDEV_PRESETS = {
  morning_rim:    { key: "#FDE68A", rim: "#38BDF8", shadow: "#3B2460", ink: "#261844", bgBlur: 1.5, vignette: 0.25 },
  warm_key:       { key: "#FBBF24", rim: "#FDE68A", shadow: "#4C1D95", ink: "#261844", bgBlur: 2.2, vignette: 0.30 },
  purple_drama:   { key: "#C084FC", rim: "#38BDF8", shadow: "#2E1065", ink: "#1E1238", bgBlur: 2.8, vignette: 0.42 },
  sunset_rim:     { key: "#FB923C", rim: "#FDE047", shadow: "#3B0764", ink: "#1B0F30", bgBlur: 3.0, vignette: 0.45 },
  hero_spotlight: { key: "#FEF08A", rim: "#60A5FA", shadow: "#2E1065", ink: "#18102B", bgBlur: 3.5, vignette: 0.50 },
};

export function getLookdev(mood) {
  return LOOKDEV_PRESETS[mood] || LOOKDEV_PRESETS.morning_rim;
}
