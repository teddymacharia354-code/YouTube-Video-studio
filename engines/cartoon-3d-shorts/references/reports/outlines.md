# Constant-Screen-Width Black Ink Outlines (`ink.ts`)
- **World Ink (`#030303`)**: Computed in Pass 2 from signed 2nd-difference depth Laplacian (`depthLo = 0.01`) and view-space normal creases (`angleLo = 35°`), tapering smoothly with distance (`widthNear = 5.1 px` at `6 m` -> `widthFar = 3.3 px` at `90 m`).
- **Character Ink (`#241726`)**: Variable-width calligraphic ring (`Pen.inkRing`, `k = 0.45`) thicker on the shadow side opposite the key light (`thickAngle(light)`).
