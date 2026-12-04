import { SvelteMap } from "svelte/reactivity";
import { coincide } from "../lib/registros.js";
import { Generador } from "./generador.svelte.js";
import { Proveedor } from "./proveedor.svelte.js";

const LIMITE = 120;
const FILTRO_VACIO = Object.freeze({ provincia: "", nivel: "", zona: "" });

export class Panel {
  config = $state(null);
  recientes = $state([]);
  filtrados = $state([]);
  ultimos = new SvelteMap();
  total = $state(0);
  conexion = $state("conectando");
  reciente = $state(null);
  filtro = $state({ ...FILTRO_VACIO });
  error = $state("");

  filtroActivo = $derived(Object.values(this.filtro).some(Boolean));

  #api;
  #conectar;
  #provincias = new Map();

  constructor(api, conectar) {
    this.#api = api;
    this.#conectar = conectar;
    this.generador = new Generador(api);
    this.proveedor = new Proveedor(api);
  }

  get exportacion() {
    return this.#api.urlExportacion(this.filtro);
  }

  async iniciar() {
    try {
      this.config = await this.#api.configuracion();
      this.config.zonas.forEach((zona) => this.#provincias.set(zona.id, zona.provincias));
      await this.#recargar();
      return this.#conectar({ alEvento: (evento) => this.#registrar(evento), alEstado: (estado) => this.#cambiar(estado) });
    } catch (error) {
      this.error = error.message;
    }
  }

  provinciasDe = (evento) => this.#provincias.get(evento.zona) ?? [evento.provincia];

  filtrar(cambios) {
    const sinZona = "provincia" in cambios && !("zona" in cambios) ? { zona: "" } : {};
    this.filtro = { ...this.filtro, ...sinZona, ...cambios };
    this.#cargarFiltrados();
  }

  limpiar() {
    this.filtrar(FILTRO_VACIO);
  }

  async #recargar() {
    const [recientes, ultimas, estado] = await Promise.all([
      this.#api.historial({}, LIMITE),
      this.#api.ultimasPorZona(),
      this.#api.estado(),
    ]);
    this.recientes = recientes;
    this.total = estado.registros;
    this.ultimos.clear();
    ultimas.forEach((evento) => this.ultimos.set(evento.zona, evento));
    await this.#cargarFiltrados();
  }

  async #cargarFiltrados() {
    const filtro = this.filtro;
    const filtrados = this.filtroActivo ? await this.#api.historial(filtro, LIMITE) : this.recientes;
    if (filtro === this.filtro) this.filtrados = filtrados;
  }

  #registrar(evento) {
    if (this.recientes.some((previo) => previo.id === evento.id)) return;
    this.total += 1;
    this.reciente = evento;
    this.ultimos.set(evento.zona, evento);
    this.recientes = [evento, ...this.recientes].slice(0, LIMITE);
    if (!this.filtroActivo) this.filtrados = this.recientes;
    else if (coincide(evento, this.filtro, this.provinciasDe)) this.filtrados = [evento, ...this.filtrados].slice(0, LIMITE);
  }

  async #cambiar(estado) {
    const recuperada = this.conexion === "reconectando" && estado === "en-vivo";
    this.conexion = estado;
    if (recuperada) await this.#recargar();
  }
}
