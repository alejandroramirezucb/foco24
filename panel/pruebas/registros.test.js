import { describe, expect, it } from "vitest";
import { alertasPorTipo, posteriores, coincide, contarNiveles, intervaloMedio, problemaDelRegistro, provinciasPorRiesgo } from "../src/lib/registros.js";

const evento = (id, segundos, nivel = "bajo", alertas = []) => ({
  id, nivel, alertas, provincia: "Chiquitos", zona: "Z0606",
  recibido_en: new Date(Date.UTC(2026, 10, 27, 16, 0, segundos)).toISOString(),
});

describe("registros recibidos", () => {
  it("mide la mediana del intervalo entre registros", () => {
    expect(intervaloMedio([evento(3, 20), evento(2, 14), evento(1, 6)])).toBe(7);
  });

  it("cuenta los registros por nivel de riesgo", () => {
    expect(contarNiveles([evento(1, 0, "alto"), evento(2, 5, "alto"), evento(3, 9)])).toEqual({ bajo: 1, medio: 0, alto: 2 });
  });

  it("distingue problemas del dato de la deriva", () => {
    expect(problemaDelRegistro(evento(1, 0, "bajo", [{ tipo: "deriva" }]))).toBe(false);
    expect(problemaDelRegistro(evento(1, 0, "bajo", [{ tipo: "faltante" }]))).toBe(true);
  });

  it("agrupa alertas por tipo y avisa del silencio", () => {
    const alertas = alertasPorTipo([evento(2, 5, "bajo", [{ tipo: "faltante" }]), evento(1, 0, "bajo", [{ tipo: "faltante" }])], true, 4);
    expect(alertas.map((alerta) => alerta.tipo)).toEqual(["silencio", "faltante"]);
  });

  it("aplica solo los filtros elegidos", () => {
    expect(coincide(evento(1, 0), { provincia: "Chiquitos", nivel: "", zona: "" })).toBe(true);
    expect(coincide(evento(1, 0), { provincia: "Sara", nivel: "", zona: "" })).toBe(false);
  });

  it("una zona compartida coincide con todas las provincias que cubre", () => {
    const provinciasDe = () => ["Ñuflo de Chávez", "Warnes"];
    expect(coincide(evento(1, 0), { provincia: "Warnes", nivel: "", zona: "" }, provinciasDe)).toBe(true);
  });
});

describe("provincias por riesgo", () => {
  it("ordena por la zona más alta y cuenta las zonas en medio o alto", () => {
    const zona = (provincia, probabilidad, nivel) => ({ provincia, probabilidad, nivel });
    const resumen = provinciasPorRiesgo([
      zona("Sara", 0.05, "bajo"), zona("Chiquitos", 0.12, "medio"), zona("Chiquitos", 0.22, "alto"), zona("Sara", 0.09, "medio"),
    ], 6);
    expect(resumen.map((p) => [p.provincia, p.maxima, p.nivel, p.enRiesgo])).toEqual([["Chiquitos", 0.22, "alto", 2], ["Sara", 0.09, "medio", 1]]);
  });

  it("cuenta una zona compartida en cada provincia que cubre", () => {
    const provinciasDe = (evento) => (evento.zona === "Z0804" ? ["Ñuflo de Chávez", "Warnes"] : [evento.provincia]);
    const resumen = provinciasPorRiesgo([{ zona: "Z0804", provincia: "Ñuflo de Chávez", probabilidad: 0.4, nivel: "alto" }], 6, provinciasDe);
    expect(resumen.map((p) => p.provincia)).toEqual(["Ñuflo de Chávez", "Warnes"]);
  });
});

describe("registros desde un cambio", () => {
  it("deja solo los que llegaron después del registro marcado", () => {
    const eventos = [{ id: 9 }, { id: 8 }, { id: 7 }, { id: 6 }];
    expect(posteriores(eventos, 7, 20).map((e) => e.id)).toEqual([9, 8]);
    expect(posteriores(eventos, 7, 1).map((e) => e.id)).toEqual([9]);
    expect(posteriores(eventos, null, 3).map((e) => e.id)).toEqual([9, 8, 7]);
  });
});
