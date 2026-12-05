<script>
  import Calibracion from "./Calibracion.svelte";
  import Efecto from "./Efecto.svelte";
  import Cajon from "../ui/Cajon.svelte";
  import Segmentado from "../ui/Segmentado.svelte";
  import { usarPanel } from "../../estado/contexto.js";
  import { ORIGENES } from "../../lib/calibracion.js";

  const CONSULTA_MS = 10000;
  const generador = usarPanel().generador;

  $effect(() => {
    generador.cargar();
    const consulta = setInterval(() => generador.cargar(), CONSULTA_MS);
    return () => clearInterval(consulta);
  });

  let calibracion = $derived(generador.calibracion);
  let generando = $derived(calibracion?.fuente === "sintetica");
  const elegir = (fuente) => calibracion && generador.calibrar({ fuente });
</script>

<div class="datos">
  <Segmentado etiqueta="Datos" enLinea opciones={ORIGENES} valor={calibracion?.fuente ?? "real"} alCambiar={elegir} />
  <Cajon titulo="Calibrar los datos generados" etiqueta="Calibrar" icono="ajustes" deshabilitado={!generando}
         atencion={Boolean(generador.error)}
         ayuda={generando ? "Elegir qué datos inventa el generador" : "Elige Generados para poder calibrar"}>
    <Calibracion />
    {#if generador.error}
      <p class="error" role="alert">No se pudo guardar el cambio: {generador.error}. Revisa que el servicio siga corriendo.</p>
    {/if}
    <Efecto />
  </Cajon>
</div>

<style>
  .datos { display: flex; align-items: center; gap: 8px; }
  .error { font-size: 13px; color: var(--alerta); }
</style>
