import { CALIBRACION_INICIAL } from "../lib/calibracion.js";

export class Generador {
  calibracion = $state(null);
  error = $state("");
  cambios = $state(0);

  #api;
  #confirmada = null;
  #cola = Promise.resolve();
  #enviando = 0;

  constructor(api) {
    this.#api = api;
  }

  async cargar() {
    if (this.#enviando) return;
    const version = this.cambios;
    try {
      const leida = await this.#api.calibracion();
      this.#confirmada ??= leida;
      if (version === this.cambios && !this.#enviando) this.calibracion = leida;
    } catch (error) {
      this.error = error.message;
    }
  }

  restablecer() {
    return this.calibrar(CALIBRACION_INICIAL);
  }

  calibrar(ajustes) {
    const version = ++this.cambios;
    this.calibracion = { ...this.calibracion, ...ajustes };
    this.#enviando += 1;
    this.#cola = this.#cola.then(() => this.#enviar(version)).finally(() => (this.#enviando -= 1));
    return this.#cola;
  }

  async #enviar(version) {
    if (version !== this.cambios) return;
    try {
      this.#confirmada = await this.#api.calibrar($state.snapshot(this.calibracion));
      if (version === this.cambios) [this.calibracion, this.error] = [this.#confirmada, ""];
    } catch (error) {
      if (version === this.cambios) [this.calibracion, this.error] = [this.#confirmada ?? this.calibracion, error.message];
    }
  }
}
