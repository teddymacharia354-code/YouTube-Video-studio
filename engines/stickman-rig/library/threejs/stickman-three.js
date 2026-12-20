// 3D World-to-Screen Projection & Billboard Placement Bridge for 2D Stickman Actors in a 3D WebGL2 / Three.js World
export function projectWorldToScreen(wx, wy, wz, vpMatrix, eyePos, fovRad, width, height) {
  const x = vpMatrix[0]*wx + vpMatrix[4]*wy + vpMatrix[8]*wz + vpMatrix[12];
  const y = vpMatrix[1]*wx + vpMatrix[5]*wy + vpMatrix[9]*wz + vpMatrix[13];
  const w = vpMatrix[3]*wx + vpMatrix[7]*wy + vpMatrix[11]*wz + vpMatrix[15];
  if (w <= 0.1) return null;
  const ndcX = x / w, ndcY = y / w;
  const dist = Math.hypot(wx - eyePos[0], wy - eyePos[1], wz - eyePos[2]);
  const ppm = (height * 0.5) / (Math.tan(fovRad * 0.5) * Math.max(dist, 0.5));
  return { x: (ndcX * 0.5 + 0.5) * width, y: (0.5 - ndcY * 0.5) * height, dist, ppm };
}
