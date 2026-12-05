<script>
  import Modulo from "../ui/Modulo.svelte";
  import Vacio from "../ui/Vacio.svelte";
  import { usarPanel } from "../../estado/contexto.js";
  import { techo } from "../../lib/escala.js";
  import { hora, porcentaje } from "../../lib/formato.js";

  const panel = usarPanel();

  const ANCHO = 420;
  const ALTO = 400;
  const IZQUIERDA = 50;
  const ARRIBA = 10;
  const ABAJO = 26;
  const PUNTOS = 60;
  const PASO = (ANCHO - IZQUIERDA - 8) / (PUNTOS - 1);

  let eventos = $derived(panel.filtrados.slice(0, PUNTOS).reverse());
  let maximo = $derived(techo(eventos.map((evento) => evento.probabilidad), panel.config.umbrales.alto));
  let y = $derived((probabilidad) => ARRIBA + (1 - probabilidad / maximo) * (ALTO - ARRIBA - ABAJO));
  let puntos = $derived(eventos.map((evento, i) => ({ x: IZQUIERDA + 4 + i * PASO, y: y(evento.probabilidad), evento })));
  let linea = $derived(puntos.map(({ x, y: alto }) => `${x},${alto}`).join(" "));
  let guias = $derived([0, panel.config.umbrales.medio, panel.config.umbrales.alto, maximo]);
  let bandas = $derived([
    { nivel: "medio", texto: "Medio", desde: panel.config.umbrales.medio, hasta: panel.config.umbrales.alto },
    { nivel: "alto", texto: "Alto", desde: panel.config.umbrales.alto, hasta: maximo },
  ]);
  let titulo = $derived(panel.filtro.zona ? `Evolución de la zona ${panel.filtro.zona}` : "Riesgo de cada registro que llega");
  let nota = $derived(panel.filtro.zona ? "Cada punto es un cálculo de esta zona" : "Cada punto es una zona recién calculada. Toca una en el mapa para ver solo la suya");
</script>

<Modulo {titulo} {nota} area="graf">
  {#if eventos.length}
    <svg viewBox="0 0 {ANCHO} {ALTO}" role="img" aria-label="Probabilidad de cada registro, el último a la derecha">
      {#each bandas as banda (banda.nivel)}
        <rect class="banda" data-nivel={banda.nivel} x={IZQUIERDA} y={y(banda.hasta)} width={ANCHO - IZQUIERDA} height={y(banda.desde) - y(banda.hasta)} />
        <text class="nombre-banda" x={ANCHO - 6} y={y(banda.hasta) + 18}>{banda.texto}</text>
      {/each}
      {#each guias as valor (valor)}
        <line class={valor === 0 || valor === maximo ? "eje" : "umbral"} x1={IZQUIERDA} x2={ANCHO} y1={y(valor)} y2={y(valor)} />
        <text class="escala" x="0" y={y(valor) + 5}>{Math.round(valor * 100)} %</text>
      {/each}
      {#if panel.filtro.zona}<polyline class="linea" points={linea} />{/if}
      {#each puntos as punto, i (punto.evento.id)}
        <circle cx={punto.x} cy={punto.y} r={i === puntos.length - 1 ? 6 : 4} data-nivel={punto.evento.nivel}>
          <title>{punto.evento.zona} | {hora(punto.evento.recibido_en)} | {porcentaje(punto.evento.probabilidad)}</title>
        </circle>
      {/each}
      <text class="pie" x={IZQUIERDA} y={ALTO - 4}>← más antiguos | {eventos.length} registros | más recientes →</text>
    </svg>
  {:else}
    <Vacio>El gráfico aparece con el primer registro.</Vacio>
  {/if}
</Modulo>

<style>
  svg { display: block; width: 100%; height: auto; max-height: 420px; }
  .eje { stroke: var(--separador); }
  .umbral { stroke: var(--relleno-fuerte); }
  .banda[data-nivel="medio"] { fill: color-mix(in oklch, var(--medio) 12%, transparent); }
  .banda[data-nivel="alto"] { fill: color-mix(in oklch, var(--alto) 12%, transparent); }
  .nombre-banda { font-size: 14px; font-weight: 600; text-anchor: end; }
  .linea { fill: none; stroke: var(--tinta); stroke-width: 1.5; stroke-linejoin: round; }
  text { font-size: 16px; fill: var(--tenue); }
  .escala { font-family: var(--cifras); }
  .pie { font-family: var(--texto); }
  [data-nivel="bajo"] { fill: var(--bajo); stroke: var(--tenue); }
  [data-nivel="medio"] { fill: var(--medio); }
  [data-nivel="alto"] { fill: var(--alto); }
</style>
