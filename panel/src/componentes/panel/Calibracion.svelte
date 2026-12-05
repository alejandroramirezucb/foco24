<script>
  import Escenarios from "./Escenarios.svelte";
  import Icono from "../ui/Icono.svelte";
  import Segmentado from "../ui/Segmentado.svelte";
  import Selector from "../ui/Selector.svelte";
  import { usarPanel } from "../../estado/contexto.js";
  import { CLIMA, FALLAS, FUEGO, MES, RITMO, aplicarEscenario, detalleDe, detalleDeMes, escenarioDe,
           mesDeSelector, mesElegido, resumenDe } from "../../lib/calibracion.js";

  const generador = usarPanel().generador;

  const MANUALES = [
    { campo: "clima", etiqueta: "Clima", opciones: CLIMA },
    { campo: "fuego", etiqueta: "Fuego hoy en la zona", opciones: FUEGO },
    { campo: "fallas", etiqueta: "Fallas en los datos", opciones: FALLAS },
  ];

  $effect(() => {
    generador.cargar();
  });

  let calibracion = $derived(generador.calibracion);
  let escenario = $derived(calibracion ? escenarioDe(calibracion) : "");
</script>

<section class="calibracion" aria-label="Calibración del generador">
  <p class="ayuda">
    Inventa las 21 variables que recibe el modelo con días reales del entrenamiento: pronóstico del clima, focos de calor
    y satélites. Cada cambio se aplica en unos segundos.
  </p>
  {#if calibracion}
    <Escenarios valor={escenario} alElegir={(valor) => generador.calibrar(aplicarEscenario(calibracion, valor))} />
    <div class="control">
      <Segmentado etiqueta="Ritmo de envío" opciones={RITMO} valor={calibracion.ritmo}
                  alCambiar={(ritmo) => generador.calibrar({ ritmo })} />
      <p class="efecto">{detalleDe(RITMO, calibracion.ritmo)}</p>
    </div>
    <details class="manual" open={escenario === ""}>
      <summary>
        <span class="giro"><Icono nombre="chevron" /></span>
        <span class="nombre">{escenario ? "Ajustar a mano" : "Ajustado a mano"}</span>
        <span class="detalle">{resumenDe(calibracion)}</span>
      </summary>
      <div class="campos">
        <div class="control">
          <Selector etiqueta="Temporada" opciones={MES} valor={mesElegido(calibracion.mes)}
                    alCambiar={(valor) => generador.calibrar({ mes: mesDeSelector(valor) })} />
          <p class="efecto">{detalleDeMes(calibracion.mes)}</p>
        </div>
        {#each MANUALES as control (control.campo)}
          <div class="control">
            <Segmentado etiqueta={control.etiqueta} opciones={control.opciones} valor={calibracion[control.campo]}
                        alCambiar={(valor) => generador.calibrar({ [control.campo]: valor })} />
            <p class="efecto">{detalleDe(control.opciones, calibracion[control.campo])}</p>
          </div>
        {/each}
      </div>
    </details>
  {/if}
  {#if generador.error}
    <p class="error" role="alert">No se pudo guardar la calibración: {generador.error}. Revisa que el servicio siga corriendo.</p>
  {/if}
</section>

<style>
  .calibracion { display: grid; gap: 16px; }
  .ayuda { font-size: 14px; line-height: 1.5; color: var(--tenue); max-width: 60ch; }
  .nombre { font-weight: 650; }
  .detalle { font-size: 13px; line-height: 1.45; color: var(--tenue); }
  .control { display: grid; gap: 6px; align-content: start; }
  .efecto { font-size: 12px; line-height: 1.45; color: var(--tenue); }
  .manual { border-top: 1px solid var(--separador); padding-top: 12px; }
  summary { display: grid; grid-template-columns: auto 1fr; gap: 2px 8px; list-style: none; cursor: pointer; }
  summary::-webkit-details-marker { display: none; }
  .giro { grid-row: span 2; align-self: start; display: flex; align-items: center; height: 1lh; transform: rotate(-90deg); transition: transform 180ms var(--salida); }
  .manual[open] .giro { transform: none; }
  .campos { display: grid; gap: 14px; margin-top: 14px; }
  .error { font-size: 13px; color: var(--alerta); }
</style>
