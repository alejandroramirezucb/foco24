<script>
  import Cifra from "../ui/Cifra.svelte";
  import Dato from "../ui/Dato.svelte";
  import EstadoConexion from "./EstadoConexion.svelte";
  import Tema from "./Tema.svelte";
  import { usarPanel } from "../../estado/contexto.js";
  import { cifra } from "../../lib/formato.js";
  import { latenciaMediana } from "../../lib/registros.js";

  const panel = usarPanel();

  let modelo = $derived(panel.config.modelo);
  let fuente = $derived(
    panel.proveedor.fuentes.length === 0 ? "Esperando informe del proveedor"
      : panel.proveedor.sintetico ? "Generador sintético" : "INPE, NASA FIRMS y Open-Meteo",
  );
  let latencia = $derived(latenciaMediana(panel.recientes));
</script>

<header class="barra">
  <h1 class="marca">Foco24</h1>
  <p class="lema">Probabilidad de fuego por zona para el día siguiente · Santa Cruz</p>
  <dl class="estado">
    <Dato etiqueta="Conexión"><EstadoConexion estado={panel.conexion} /></Dato>
    <Dato etiqueta="Fuente" separado>{fuente}</Dato>
    <Dato etiqueta="Modelo" separado>
      <span title={modelo.descripcion}>{modelo.algoritmo} · {modelo.version}</span>
    </Dato>
    <Dato etiqueta="Latencia mediana" separado>
      <Cifra>{latencia === null ? "Sin datos" : `${cifra(latencia, 2, true)} ms`}</Cifra>
    </Dato>
  </dl>
  <div class="ajustes"><Tema /></div>
</header>

<style>
  .barra {
    position: sticky;
    top: 0;
    z-index: 30;
    display: flex;
    align-items: center;
    gap: 24px;
    min-height: 60px;
    padding: 0 24px;
    border-bottom: 1px solid var(--contorno);
    background: var(--vidrio);
    -webkit-backdrop-filter: var(--desenfoque);
    backdrop-filter: var(--desenfoque);
    box-shadow: inset 0 1px 0 var(--brillo);
  }
  .marca { font-size: 20px; font-weight: 800; letter-spacing: -0.02em; white-space: nowrap; }
  .lema { color: var(--tenue); font-size: 14px; }
  .estado { display: flex; gap: 14px; margin-left: auto; white-space: nowrap; }

  @media (max-width: 1180px) {
    .lema { display: none; }
  }

  @media (max-width: 900px) {
    .barra { position: static; flex-wrap: wrap; padding: 10px 16px; gap: 8px 16px; }
    .lema { display: none; }
    .ajustes { margin-left: auto; }
    .estado { order: 1; display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 8px 16px; width: 100%; margin-left: 0; white-space: normal; }
  }
</style>
