const CONSULTA_MS = 10000;
const SIN_FOCOS = Object.freeze({ fuente: null, actualizado_en: null, puntos: [] });

export class Proveedor {
  fuentes = $state([]);
  focos = $state.raw(SIN_FOCOS);
  sintetico = $derived(this.fuentes.some((fuente) => fuente.nombre === "generador"));

  #api;
  #enCamino = null;

  constructor(api) {
    this.#api = api;
  }

  vigilar() {
    this.cargar();
    const consulta = setInterval(() => this.cargar(), CONSULTA_MS);
    return () => clearInterval(consulta);
  }

  cargar() {
    return (this.#enCamino ??= this.#consultar().finally(() => (this.#enCamino = null)));
  }

  async #consultar() {
    const [fuentes, focos] = await Promise.allSettled([this.#api.fuentes(), this.#api.focos()]);
    this.fuentes = fuentes.status === "fulfilled" ? fuentes.value : [];
    const nuevos = focos.status === "fulfilled" ? focos.value : SIN_FOCOS;
    if (nuevos.actualizado_en !== this.focos.actualizado_en) this.focos = nuevos;
  }
}
