export type Point = { x: number; y: number };
export type Line = { start: Point; end: Point; entry: "left" | "right" };
export const initial: Line = {
  start: { x: 0.12, y: 0.5 },
  end: { x: 0.88, y: 0.5 },
  entry: "left",
};
export type Clip = {
  file: File;
  url: string;
  name: string;
  size: number;
  duration: number;
  width: number;
  height: number;
};
