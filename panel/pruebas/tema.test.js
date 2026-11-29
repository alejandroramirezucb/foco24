import { describe, expect, it } from "vitest";
import { contrario, temaInicial } from "../src/lib/tema.js";

describe("tema del panel", () => {
  it("respeta el tema que eligió la persona", () => {
    expect(temaInicial("claro", true)).toBe("claro");
    expect(temaInicial("oscuro", false)).toBe("oscuro");
  });

  it("sigue al sistema cuando no hay elección guardada", () => {
    expect(temaInicial(null, true)).toBe("oscuro");
    expect(temaInicial(null, false)).toBe("claro");
  });

  it("ignora un valor guardado desconocido", () => {
    expect(temaInicial("sepia", true)).toBe("oscuro");
  });

  it("alterna entre claro y oscuro", () => {
    expect(contrario("claro")).toBe("oscuro");
    expect(contrario("oscuro")).toBe("claro");
  });
});
