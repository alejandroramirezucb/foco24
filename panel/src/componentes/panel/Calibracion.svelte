<script>
  import Boton from "../ui/Boton.svelte";
  import Segmentado from "../ui/Segmentado.svelte";
  import Selector from "../ui/Selector.svelte";
  import { usarPanel } from "../../estado/contexto.js";
  import { CLIMA, FALLAS, FUEGO, MES, RITMO, detalleDe, detalleDeMes, esInicial, mesDeSelector, mesElegido } from "../../lib/calibracion.js";

  const generador = usarPanel().generador;

  const CONTROLES = [
    { campo: "clima", etiqueta: "Clima", opciones: CLIMA },
    { campo: "fuego", etiqueta: "Fuego hoy en la zona", opciones: FUEGO },
    { campo: "fallas", etiqueta: "Fallas en los datos", opciones: FALLAS },
    { campo: "ritmo", etiqueta: "Ritmo de envío", opciones: RITMO },
  ];

  $effect(() => {
    generador.cargar();
  });

  let calibracion = $derived(generador.calibracion);
</script>

<section class="calibracion" aria-label="Calibración del generador">
  <header class="cabeza">
    <p class="ayuda">Elige qué datos inventa el generador. El cambio vale desde el próximo registro.</p>
    {#if calibracion}
      <Boton disabled={esInicial(calibracion)} onclick={() => generador.restablecer()}>Volver a lo normal</Boton>
    {/if}
  </header>
  {#if calibracion}
    <div class="campos">
      <div class="control">
        <Selector etiqueta="Temporada" opciones={MES} valor={mesElegido(calibracion.mes)}
                  alCambiar={(valor) => generador.calibrar({ mes: mesDeSelector(valor) })} />
        <p class="efecto">{detalleDeMes(calibracion.mes)}</p>
      </div>
      {#each CONTROLES as control (control.campo)}
        <div class="control">
          <Segmentado etiqueta={control.etiqueta} opciones={control.opciones} valor={calibracion[control.campo]}
                      alCambiar={(valor) => generador.calibrar({ [control.campo]: valor })} />
          <p class="efecto">{detalleDe(control.opciones, calibracion[control.campo])}</p>
        </div>
      {/each}
    </div>
  {/if}
  {#if generador.error}
    <p class="error" role="alert">No se pudo guardar la calibración: {generador.error}. Revisa que el servicio siga corriendo.</p>
  {/if}
</section>

<style>
  .calibracion { margin-top: 12px; padding-top: 12px; border-top: 1px solid var(--separador); }
  .cabeza { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px 16px; margin-bottom: 12px; }
  .ayuda { flex: 1 1 260px; font-size: 13px; color: var(--tenue); }
  .campos { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 280px), 1fr)); gap: 14px 16px; }
  .control { display: grid; gap: 6px; align-content: start; }
  .efecto { min-height: 2.9em; font-size: 12px; line-height: 1.45; color: var(--tenue); }
  .error { margin-top: 10px; font-size: 13px; color: var(--alerta); }
</style>
