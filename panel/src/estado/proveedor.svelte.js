const CONSULTA_MS = 10000;

export class Proveedor {
  fuentes = $state([]);
  sintetico = $derived(this.fuentes.some((fuente) => fuente.nombre === "generador"));

  #api;

  constructor(api) {
    this.#api = api;
  }

  vigilar() {
    this.cargar();
    const consulta = setInterval(() => this.cargar(), CONSULTA_MS);
    return () => clearInterval(consulta);
  }

  async cargar() {
    try {
      this.fuentes = await this.#api.fuentes();
    } catch {
      this.fuentes = [];
    }
  }
}
