<script>
  import { onMount } from "svelte";
  import Barra from "./componentes/panel/Barra.svelte";
  import DatosRecibidos from "./componentes/panel/DatosRecibidos.svelte";
  import Filtros from "./componentes/panel/Filtros.svelte";
  import Fondo from "./componentes/panel/Fondo.svelte";
  import Fuentes from "./componentes/panel/Fuentes.svelte";
  import Grafico from "./componentes/panel/Grafico.svelte";
  import Historial from "./componentes/panel/Historial.svelte";
  import Mapa from "./componentes/panel/Mapa.svelte";
  import Prediccion from "./componentes/panel/Prediccion.svelte";
  import Provincias from "./componentes/panel/Provincias.svelte";
  import Sistema from "./componentes/panel/Sistema.svelte";
  import Codigo from "./componentes/ui/Codigo.svelte";
  import Mosaico from "./componentes/panel/Mosaico.svelte";
  import Seccion from "./componentes/ui/Seccion.svelte";
  import Vacio from "./componentes/ui/Vacio.svelte";
  import { proveerPanel } from "./estado/contexto.js";
  import { Panel } from "./estado/panel.svelte.js";
  import { api } from "./lib/api.js";
  import { conectar } from "./lib/eventos.js";

  const panel = new Panel(api, conectar);
  proveerPanel(panel);

  onMount(() => {
    const desconexion = panel.iniciar();
    const dejarDeVigilar = panel.proveedor.vigilar();
    return () => {
      dejarDeVigilar();
      desconexion.then((desconectar) => desconectar?.());
    };
  });
</script>

<Fondo />

{#if panel.config}
  <Barra />
  <Mosaico>
    <Filtros />
    <Mapa />
    <Provincias />
    <Prediccion />
    <Seccion titulo="Registros recibidos" area="sreg" />
    <Grafico />
    <Historial />
    <Seccion titulo="Cómo se obtienen los datos" area="ssis" />
    <Sistema />
    <Fuentes />
    <DatosRecibidos />
  </Mosaico>
{:else}
  <div class="aviso">
    {#if panel.error}
      <Vacio>No se pudo cargar el panel: {panel.error}. Revisa que el servicio esté corriendo con <Codigo>python -m servicio</Codigo>.</Vacio>
    {:else}
      <Vacio>Cargando Foco24…</Vacio>
    {/if}
  </div>
{/if}

<style>
  .aviso { padding: 48px 24px; }
</style>
