import { describe, expect, it } from "vitest";
import { techo } from "../src/lib/escala.js";

describe("escala del gráfico", () => {
  it("deja lugar sobre el umbral alto cuando las probabilidades son bajas", () => {
    expect(techo([0.03, 0.08], 0.19)).toBe(0.3);
  });

  it("sube hasta la decena que contiene la probabilidad más alta", () => {
    expect(techo([0.05, 0.62], 0.19)).toBe(0.7);
  });

  it("nunca pasa del 100 por ciento", () => {
    expect(techo([0.97], 0.19)).toBe(1);
  });
});
