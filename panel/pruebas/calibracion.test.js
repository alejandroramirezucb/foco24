import { describe, expect, it } from "vitest";
import { CALIBRACION_INICIAL, ESCENARIOS, aplicarEscenario, escenarioDe, etiquetaDeOrigen, ORIGENES, resumenDe, CLIMA, MES, RITMO, detalleDe, detalleDeMes, esInicial, mesDeSelector, mesElegido } from "../src/lib/calibracion.js";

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

describe("escenarios listos", () => {
  it("aplicar uno cambia todo menos el ritmo que eligió la persona", () => {
    const rapido = { ...CALIBRACION_INICIAL, ritmo: "rapido" };
    expect(aplicarEscenario(rapido, "incendios")).toEqual({ mes: 9, clima: "extremo", fuego: "con_fuego", fallas: "normal", ritmo: "rapido" });
  });

  it("reconoce el escenario activo aunque cambie el ritmo", () => {
    expect(escenarioDe(CALIBRACION_INICIAL)).toBe("tipico");
    expect(escenarioDe(aplicarEscenario({ ...CALIBRACION_INICIAL, ritmo: "lento" }, "lluvias"))).toBe("lluvias");
  });

  it("si la persona ajusta un control a mano, ya no es ningún escenario", () => {
    expect(escenarioDe({ ...aplicarEscenario(CALIBRACION_INICIAL, "incendios"), clima: "seco" })).toBe("");
  });

  it("cada escenario tiene nombre y explica qué esperar", () => {
    expect(ESCENARIOS.map((escenario) => escenario.valor)).toEqual(["tipico", "incendios", "lluvias", "fallas"]);
    expect(ESCENARIOS.every((escenario) => escenario.texto && escenario.detalle)).toBe(true);
  });
});

describe("resumen del ajuste manual", () => {
  it("nombra en una línea lo que está inventando el generador", () => {
    expect(resumenDe(CALIBRACION_INICIAL)).toBe("Mes de mañana · Clima normal · Fuego natural · Sin fallas");
    expect(resumenDe(aplicarEscenario(CALIBRACION_INICIAL, "incendios"))).toBe("Septiembre · Clima extremo · Con fuego · Sin fallas");
  });
});

describe("origen de los datos", () => {
  it("ofrece los datos reales del proveedor y los simulados del generador", () => {
    expect(ORIGENES.map((origen) => origen.valor)).toEqual(["real", "sintetica"]);
    expect(etiquetaDeOrigen({ fuente: "sintetica" })).toBe("Datos simulados");
    expect(etiquetaDeOrigen({ fuente: "real" })).toBe("Datos reales");
    expect(etiquetaDeOrigen(null)).toBe("Datos");
  });
});
