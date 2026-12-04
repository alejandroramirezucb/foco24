import { describe, expect, it } from "vitest";
import { Panel } from "../src/estado/panel.svelte.js";
import { Proveedor } from "../src/estado/proveedor.svelte.js";
import { diferido, esperar } from "./diferido.js";

const evento = (id, nivel = "alto", zona = "Z0606") => ({ id, nivel, zona, provincia: "Chiquitos", alertas: [] });

function panelEnVivo(historial) {
  const conexion = {};
  const api = {
    configuracion: async () => ({ zonas: [{ id: "Z0606", provincias: ["Chiquitos"] }] }),
    historial,
    ultimasPorZona: async () => [],
    estado: async () => ({ registros: 0 }),
  };
  return { panel: new Panel(api, (oyentes) => Object.assign(conexion, oyentes) && (() => {})), conexion };
}

describe("panel sin carreras", () => {
  it("filtra al instante lo que ya tiene y no pierde un evento que llega durante la consulta", async () => {
    const consulta = diferido();
    const { panel, conexion } = panelEnVivo((filtro) => (filtro.nivel ? consulta.promesa : Promise.resolve([evento(1), evento(2, "bajo")])));
    await panel.iniciar();
    panel.filtrar({ nivel: "alto" });
    expect(panel.filtrados.map((e) => e.id)).toEqual([1]);
    conexion.alEvento(evento(3));
    consulta.resolver([evento(1), evento(0)]);
    await esperar();
    expect(panel.filtrados.map((e) => e.id)).toEqual([3, 1, 0]);
  });

  it("abre la conexión antes de pedir el historial y conserva lo que llega mientras carga", async () => {
    const carga = diferido();
    const { panel, conexion } = panelEnVivo(() => carga.promesa);
    const inicio = panel.iniciar();
    await esperar();
    conexion.alEvento(evento(9));
    carga.resolver([evento(8)]);
    await inicio;
    expect(panel.recientes.map((e) => e.id)).toEqual([9, 8]);
    expect(panel.total).toBe(1);
  });
});

describe("consulta del proveedor", () => {
  it("no superpone consultas si la anterior sigue en camino", async () => {
    const fuentes = diferido();
    let llamadas = 0;
    const proveedor = new Proveedor({ fuentes: () => (llamadas++, fuentes.promesa), focos: async () => ({}) });
    const a = proveedor.cargar();
    const b = proveedor.cargar();
    fuentes.resolver([]);
    await Promise.all([a, b]);
    expect(llamadas).toBe(1);
  });
});
