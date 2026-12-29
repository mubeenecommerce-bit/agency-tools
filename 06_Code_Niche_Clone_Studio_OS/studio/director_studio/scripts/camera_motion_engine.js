/**
 * Department 05 — Camera Motion Director Engine
 * 23-frame slow-in/out cubic-bezier glides, whip-pans, parallax depth ratios,
 * Dutch tilts, and subtle handheld breathing (zero robotic linear snaps).
 */
export function cubicBezierEase(t) {
  const x = Math.max(0, Math.min(1, t));
  return 1 - Math.pow(1 - x, 3);
}

export function glide23Frames(localFrame, totalGlideFrames = 23) {
  const x = Math.max(0, Math.min(1, localFrame / Math.max(1, totalGlideFrames)));
  return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
}

export function solveCameraRig(move, localFrame, durationFrames, parallaxDepth = 1.0) {
  const t = Math.max(0, Math.min(1, localFrame / Math.max(1, durationFrames)));
  const e = cubicBezierEase(t);
  const g = glide23Frames(localFrame, 23);
  const breathY = Math.sin(localFrame * 0.08) * 2.2 * parallaxDepth;

  let scale = 1.0, tx = 0, ty = breathY, rot = 0;
  if (move === "23f_push_in") {
    scale = 1.0 + 0.12 * g * parallaxDepth;
  } else if (move === "whip_pan_right") {
    scale = 1.08;
    tx = (1 - g) * -220 * parallaxDepth;
  } else if (move === "dolly_track") {
    scale = 1.06;
    tx = (28 - 56 * e) * parallaxDepth;
  } else if (move === "dutch_push_in") {
    scale = 1.04 + 0.11 * e * parallaxDepth;
    rot = 3.6 * g * parallaxDepth;
  } else if (move === "impact_zoom") {
    const decay = Math.exp(-localFrame * 0.16);
    scale = 1.0 + 0.16 * g * parallaxDepth;
    tx = Math.sin(localFrame * 2.2) * 14 * decay * parallaxDepth;
    ty += Math.cos(localFrame * 1.8) * 10 * decay * parallaxDepth;
  }
  return { scale, tx, ty, rot };
}
