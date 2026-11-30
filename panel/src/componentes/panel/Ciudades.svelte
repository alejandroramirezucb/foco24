<script>
  import { CIUDADES, proyectar } from "../../lib/mapa.js";

  const ROTULOS = {
    derecha: { dx: 9, dy: 0, ancla: "start" },
    izquierda: { dx: -9, dy: 0, ancla: "end" },
    abajo: { dx: 0, dy: 16, ancla: "middle" },
  };
  const ciudades = CIUDADES.map((ciudad) => ({
    ...ciudad,
    ...proyectar(ciudad.latitud, ciudad.longitud),
    rotulo: ROTULOS[ciudad.lado ?? "derecha"],
  }));
</script>

<g class="ciudades" aria-hidden="true">
  {#each ciudades as ciudad (ciudad.nombre)}
    <g class={["ciudad", { capital: ciudad.capital }]}>
      <circle cx={ciudad.x} cy={ciudad.y} r={ciudad.capital ? 5.5 : 4} />
      <text x={ciudad.x + ciudad.rotulo.dx} y={ciudad.y + ciudad.rotulo.dy} text-anchor={ciudad.rotulo.ancla}>{ciudad.nombre}</text>
    </g>
  {/each}
</g>

<style>
  circle { fill: var(--sobre-tinta); stroke: var(--tinta); stroke-width: 2; }
  text {
    font: 600 14px var(--texto);
    fill: var(--tinta);
    dominant-baseline: central;
    pointer-events: none;
    paint-order: stroke;
    stroke: var(--material-solido);
    stroke-width: 4px;
    stroke-linejoin: round;
  }
  .capital text { font-size: 16px; font-weight: 800; }
  .capital circle { fill: var(--tinta); stroke: var(--sobre-tinta); }

  @media (max-width: 600px) {
    text { display: none; }
  }
</style>
