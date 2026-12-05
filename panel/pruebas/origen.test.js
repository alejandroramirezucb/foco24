import { describe, expect, it } from "vitest";
import { COLUMNAS_HISTORIAL } from "../src/lib/columnas.js";
import { esGenerado } from "../src/lib/registros.js";

const origen = COLUMNAS_HISTORIAL.find((columna) => columna.titulo === "Origen");

describe("dato generado", () => {
  it("reconoce el registro que inventó el generador", () => {
    expect(esGenerado({ origen: "sintetica" })).toBe(true);
    expect(esGenerado({ origen: "real" })).toBe(false);
    expect(esGenerado({})).toBe(false);
  });

  it("el historial dice de dónde salió cada registro", () => {
    expect(origen.valor({ origen: "sintetica" })).toBe("Dato generado");
    expect(origen.valor({ origen: "real" })).toBe("Dato real");
  });
});
