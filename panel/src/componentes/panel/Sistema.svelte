<script>
  import EstadoConexion from "./EstadoConexion.svelte";
  import ListaAlertas from "./ListaAlertas.svelte";
  import Cifra from "../ui/Cifra.svelte";
  import Dato from "../ui/Dato.svelte";
  import Modulo from "../ui/Modulo.svelte";
  import { usarPanel } from "../../estado/contexto.js";
  import { cifra } from "../../lib/formato.js";
  import { duracion } from "../../lib/fuentes.js";
  import { alertasPorTipo, intervaloMedio, latenciaMediana } from "../../lib/registros.js";

  const panel = usarPanel();
  const VISIBLES = 4;
  const VENTANA_ALERTA = 10;

  let ahora = $state(Date.now());

  $effect(() => {
    const reloj = setInterval(() => (ahora = Date.now()), 1000);
    return () => clearInterval(reloj);
  });

  let ultimo = $derived(panel.recientes[0]);
  let silencio = $derived(panel.conexion === "silencio");
  let desde = $derived(ultimo ? Math.max(0, (ahora - new Date(ultimo.recibido_en).getTime()) / 1000) : null);
  let intervalo = $derived(intervaloMedio(panel.recientes));
  let zonas = $derived(panel.config.zonas.length);
  let modelo = $derived(panel.config.modelo);
  let latencia = $derived(latenciaMediana(panel.recientes));
  let alertas = $derived(alertasPorTipo(panel.recientes, silencio, VISIBLES));
  let activa = $derived(silencio || panel.recientes.slice(0, VENTANA_ALERTA).some((evento) => evento.alertas.length > 0));
</script>

<Modulo titulo="Sistema y alertas" area="sist" alerta={activa}>
  <dl class="sistema">
    <Dato etiqueta="Conexión" disposicion="en-linea"><EstadoConexion estado={panel.conexion} /></Dato>
    <Dato etiqueta="Modelo" disposicion="en-linea"><span title={modelo.descripcion}>{modelo.algoritmo} · {modelo.version}</span></Dato>
    <Dato etiqueta="Registros recibidos" disposicion="en-linea"><Cifra>{cifra(panel.total, 0)}</Cifra></Dato>
    <Dato etiqueta="Último dato" disposicion="en-linea">
      {#if desde === null}Sin datos{:else}<Cifra>hace {cifra(desde, 0)} s</Cifra>{/if}
    </Dato>
    <Dato etiqueta="Intervalo entre datos" disposicion="en-linea">
      {#if intervalo === null}Sin datos{:else}<Cifra>{cifra(intervalo, 2, true)} s</Cifra>{/if}
    </Dato>
    <Dato etiqueta="Vuelta a las {zonas} zonas" disposicion="en-linea">
      {#if intervalo === null}Sin datos{:else}<Cifra>{duracion(intervalo * zonas)}</Cifra>{/if}
    </Dato>
    <Dato etiqueta="Latencia mediana" disposicion="en-linea">
      {#if latencia === null}Sin datos{:else}<Cifra>{cifra(latencia, 2, true)} ms</Cifra>{/if}
    </Dato>
  </dl>
  <ListaAlertas {alertas} />
</Modulo>

<style>
  .sistema { display: grid; gap: 6px; }
</style>
