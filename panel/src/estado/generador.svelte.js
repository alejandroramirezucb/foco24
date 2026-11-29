import { CALIBRACION_INICIAL } from "../lib/calibracion.js";

export class Generador {
  calibracion = $state(null);
  error = $state("");

  #api;

  constructor(api) {
    this.#api = api;
  }

  async cargar() {
    try {
      this.calibracion = await this.#api.calibracion();
    } catch (error) {
      this.error = error.message;
    }
  }

  restablecer() {
    return this.calibrar(CALIBRACION_INICIAL);
  }

  async calibrar(cambios) {
    const anterior = this.calibracion;
    this.calibracion = { ...anterior, ...cambios };
    try {
      this.calibracion = await this.#api.calibrar(this.calibracion);
      this.error = "";
    } catch (error) {
      this.calibracion = anterior;
      this.error = error.message;
    }
  }
}
