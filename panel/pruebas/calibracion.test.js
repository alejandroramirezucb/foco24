import { describe, expect, it } from "vitest";
import { CALIBRACION_INICIAL, CLIMA, MES, RITMO, detalleDe, detalleDeMes, esInicial, mesDeSelector, mesElegido } from "../src/lib/calibracion.js";

describe("temporada del generador", () => {
  it("ofrece el mes de mañana y los doce meses", () => {
    expect(MES).toHaveLength(13);
    expect(MES[0].valor).toBe("");
  });

  it("traduce entre el selector y la calibración", () => {
    expect(mesElegido(null)).toBe("");
    expect(mesElegido(8)).toBe("8");
    expect(mesDeSelector("")).toBeNull();
    expect(mesDeSelector("8")).toBe(8);
  });
});

describe("calibración inicial", () => {
  it("reconoce la calibración por defecto y cualquier cambio", () => {
    expect(esInicial({ ...CALIBRACION_INICIAL })).toBe(true);
    expect(esInicial({ ...CALIBRACION_INICIAL, clima: "seco" })).toBe(false);
  });
});

describe("explicación de cada opción", () => {
  it("describe la opción elegida y no falla con una desconocida", () => {
    expect(detalleDe(RITMO, "rapido")).toBe("Un registro cada 1 a 2 segundos");
    expect(detalleDe(CLIMA, "otro")).toBe("");
  });
});

describe("explicación de la temporada", () => {
  it("nombra el mes elegido o el de la fecha predicha", () => {
    expect(detalleDeMes(9)).toContain("septiembre");
    expect(detalleDeMes(null)).toBe("Días reales del mes de la fecha que se predice");
  });
});
