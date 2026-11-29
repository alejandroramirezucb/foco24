import { describe, expect, it } from "vitest";
import { duracion, edad, vigencia } from "../src/lib/fuentes.js";

const AHORA = Date.parse("2026-11-27T16:00:00Z");
const fuente = (respuesta_en, cada_s = 600) => ({ nombre: "inpe", respuesta_en, cada_s });

describe("vigencia del proveedor", () => {
  it("está al día si respondió dentro de dos periodos", () => {
    expect(vigencia(fuente("2026-11-27T15:45:00Z"), AHORA)).toBe("al-dia");
  });

  it("está atrasada si pasó más de dos periodos sin responder", () => {
    expect(vigencia(fuente("2026-11-27T15:30:00Z"), AHORA)).toBe("atrasada");
  });

  it("no tiene respuesta si nunca respondió", () => {
    expect(vigencia(fuente(null), AHORA)).toBe("sin-respuesta");
  });
});

describe("duración legible", () => {
  it("usa segundos, minutos u horas según el tamaño", () => {
    expect(duracion(45)).toBe("45 s");
    expect(duracion(600)).toBe("10 min");
    expect(duracion(10800)).toBe("3 h");
    expect(duracion(null)).toBe("Sin dato");
  });

  it("mide la edad de una respuesta en segundos", () => {
    expect(edad("2026-11-27T15:59:30Z", AHORA)).toBe(30);
    expect(edad(null, AHORA)).toBeNull();
  });
});
