import { CALIBRACION_INICIAL } from "../lib/calibracion.js";

export class Generador {
  calibracion = $state(null);
  error = $state("");

  #api;
  #version = 0;
  #confirmada = null;
  #cola = Promise.resolve();

  constructor(api) {
    this.#api = api;
  }

  async cargar() {
    const version = this.#version;
    try {
      const leida = await this.#api.calibracion();
      this.#confirmada ??= leida;
      if (version === this.#version) this.calibracion = leida;
    } catch (error) {
      this.error = error.message;
    }
  }

  restablecer() {
    return this.calibrar(CALIBRACION_INICIAL);
  }

  calibrar(cambios) {
    const version = ++this.#version;
    this.calibracion = { ...this.calibracion, ...cambios };
    this.#cola = this.#cola.then(() => this.#enviar(version));
    return this.#cola;
  }

  async #enviar(version) {
    if (version !== this.#version) return;
    try {
      this.#confirmada = await this.#api.calibrar($state.snapshot(this.calibracion));
      if (version === this.#version) [this.calibracion, this.error] = [this.#confirmada, ""];
    } catch (error) {
      if (version === this.#version) [this.calibracion, this.error] = [this.#confirmada ?? this.calibracion, error.message];
    }
  }
}
