/// <reference types="vite/client" />

declare module "@matrix" {
  import type { LandMatrixRow } from "./types";
  const value: LandMatrixRow[];
  export default value;
}

declare module "@air-matrix" {
  import type { AirMatrixRow } from "./types";
  const value: AirMatrixRow[];
  export default value;
}

declare module "@navy-matrix" {
  import type { NavyMatrixRow } from "./types";
  const value: NavyMatrixRow[];
  export default value;
}
