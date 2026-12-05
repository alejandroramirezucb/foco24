<script>
  import Calibracion from "./Calibracion.svelte";
  import Efecto from "./Efecto.svelte";
  import Cajon from "../ui/Cajon.svelte";
  import Opciones from "../ui/Opciones.svelte";
  import { usarPanel } from "../../estado/contexto.js";
  import { ORIGENES, etiquetaDeOrigen } from "../../lib/calibracion.js";

  const CONSULTA_MS = 10000;
  const generador = usarPanel().generador;

  $effect(() => {
    generador.cargar();
    const consulta = setInterval(() => generador.cargar(), CONSULTA_MS);
    return () => clearInterval(consulta);
  });

  let calibracion = $derived(generador.calibracion);
  let simulado = $derived(calibracion?.fuente === "sintetica");
</script>

<Cajon titulo="Origen de los datos" etiqueta={etiquetaDeOrigen(calibracion)} icono="ajustes"
       ayuda="Elegir entre datos reales y simulados" destacado={simulado}>
  {#if calibracion}
    <Opciones leyenda="¿De dónde salen los datos?" opciones={ORIGENES} valor={calibracion.fuente}
              alElegir={(fuente) => generador.calibrar({ fuente })} />
    {#if simulado}<Calibracion />{/if}
  {/if}
  {#if generador.error}
    <p class="error" role="alert">No se pudo guardar el cambio: {generador.error}. Revisa que el servicio siga corriendo.</p>
  {/if}
  <Efecto />
</Cajon>

<style>
  .error { font-size: 13px; color: var(--alerta); }
</style>
