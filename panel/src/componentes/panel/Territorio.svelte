<script>
  import Celda from "./Celda.svelte";
  import Ciudades from "./Ciudades.svelte";
  import { usarPanel } from "../../estado/contexto.js";
  import { centesimos } from "../../lib/formato.js";
  import { CAJA, CONTORNO, PROVINCIAS, proyectar, rectanguloDe } from "../../lib/mapa.js";

  let { caja, vigente, conteos, puntos, conFocos, senalada, alSenalar } = $props();

  const panel = usarPanel();
  const id = $props.id();

  let zonas = $derived(panel.config.zonas);
  let marcas = $derived(puntos.map(([latitud, longitud]) => proyectar(latitud, longitud)));
  let rotuladas = $derived(zonas.map((zona) => ({ zona, evento: panel.ultimos.get(zona.id) }))
    .filter(({ evento }) => evento && evento.nivel !== "bajo"));
  let aros = $derived([
    ["reciente", zonas.find((zona) => zona.id === panel.reciente?.zona), panel.reciente?.id],
    ["senalada", senalada, senalada?.id],
    ["elegida", zonas.find((zona) => zona.id === panel.filtro.zona), panel.filtro.zona],
  ].filter(([, zona]) => zona));

  function atenuada(zona, evento) {
    const { provincia, nivel } = panel.filtro;
    return Boolean((provincia && !zona.provincias.includes(provincia)) || (nivel && evento?.nivel !== nivel));
  }

  function elegir(zona) {
    const otraProvincia = panel.filtro.provincia && !zona.provincias.includes(panel.filtro.provincia);
    panel.filtrar({ zona: panel.filtro.zona === zona.id ? "" : zona.id, ...(otraProvincia ? { provincia: "" } : {}) });
  }
</script>

<svg viewBox="{caja.x} {caja.y} {caja.ancho} {caja.alto}" style:--escala={caja.ancho / CAJA.ancho} role="group" aria-label="Mapa del departamento de Santa Cruz por zonas"
     onpointerleave={() => alSenalar(null)}>
  <defs><clipPath id="{id}-departamento"><path d={CONTORNO} /></clipPath></defs>
  <path class="tierra" d={CONTORNO} />
  <g clip-path="url(#{id}-departamento)">
    {#each zonas as zona (zona.id)}
      {@const evento = panel.ultimos.get(zona.id)}
      <Celda {zona} {evento} escala={caja.ancho / CAJA.ancho} focos={conFocos ? (conteos.get(zona.id) ?? 0) : null}
             anterior={Boolean(evento && evento.fecha !== vigente)} elegida={panel.filtro.zona === zona.id}
             resaltada={zona.provincias.includes(panel.filtro.provincia)}
             atenuada={atenuada(zona, evento)} alElegir={elegir} {alSenalar} />
    {/each}
    <g class="focos" aria-hidden="true">
      {#each marcas as marca, i (i)}<circle cx={marca.x} cy={marca.y} r="3.4" />{/each}
    </g>
    <g class="cifras" aria-hidden="true">
      {#each rotuladas as { zona, evento } (zona.id)}
        {@const rectangulo = rectanguloDe(zona)}
        <text x={rectangulo.x + rectangulo.ancho / 2} y={rectangulo.y + rectangulo.alto / 2} data-nivel={evento.nivel}
              class={{ atenuada: atenuada(zona, evento) }}>{centesimos(evento.probabilidad)}</text>
      {/each}
    </g>
  </g>
  <path class="provincias" d={PROVINCIAS} />
  <path class="borde" d={CONTORNO} />
  <Ciudades escala={caja.ancho / CAJA.ancho} />
  {#each aros as [tipo, zona, clave] (tipo)}
    {@const rectangulo = rectanguloDe(zona)}
    {#key clave}
      <rect class="aro {tipo}" x={rectangulo.x} y={rectangulo.y} width={rectangulo.ancho} height={rectangulo.alto} rx={7 * caja.ancho / CAJA.ancho} />
    {/key}
  {/each}
</svg>

<style>
  svg { display: block; width: 100%; height: auto; overflow: visible; }
  .tierra { fill: var(--relleno); }
  .provincias { fill: none; stroke: var(--tinta); stroke-opacity: 0.3; stroke-width: calc(1.2px * var(--escala)); stroke-dasharray: calc(5px * var(--escala)) calc(3px * var(--escala)); pointer-events: none; }
  .borde { fill: none; pointer-events: none; stroke: var(--tinta); stroke-opacity: 0.45; stroke-width: calc(2px * var(--escala)); stroke-linejoin: round; }
  .focos circle { r: calc(3.4px * var(--escala)); fill: var(--tinta); stroke: var(--sobre-tinta); stroke-width: calc(1.2px * var(--escala)); }
  text { dominant-baseline: central; pointer-events: none; }
  .cifras text { font: 700 calc(15px * var(--escala) * (1.25 - 0.25 * var(--escala))) var(--cifras); text-anchor: middle; transition: opacity 200ms ease; }
  .cifras [data-nivel="medio"] { fill: var(--sobre-medio); }
  .cifras [data-nivel="alto"] { fill: var(--sobre-alto); }
  .cifras .atenuada { opacity: 0.25; }
  .aro { fill: none; pointer-events: none; transform-box: fill-box; transform-origin: center; }
  .reciente { stroke: var(--tinta); stroke-width: calc(2.5px * var(--escala)); animation: llegar 420ms var(--salida); }
  .senalada { stroke: var(--tinta); stroke-width: calc(2px * var(--escala)); stroke-opacity: 0.7; }
  .elegida { stroke: var(--foco); stroke-width: calc(4px * var(--escala)); }

  @keyframes llegar { from { opacity: 0; transform: scale(1.5); } }

  @media (max-width: 600px) {
    .cifras { display: none; }
  }
</style>
