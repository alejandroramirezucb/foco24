<script>
  import { centesimos, porcentaje } from "../../lib/formato.js";

  let { zona, evento, anterior = false, reciente = false, elegida = false, atenuada = false, alElegir } = $props();

  let probabilidad = $derived(evento ? porcentaje(evento.probabilidad) : "sin predicción");
  let descripcion = $derived(`${zona.id}, ${zona.provincia}, ${probabilidad}${anterior ? ", de un día anterior" : ""}`);
</script>

<button
  class={["tesela", { anterior, reciente, elegida, atenuada }]}
  style:grid-row={zona.fila}
  style:grid-column={zona.columna + 1}
  data-nivel={evento?.nivel ?? "sin-dato"}
  aria-pressed={elegida}
  aria-label={descripcion}
  onclick={() => alElegir(zona)}
>{evento ? centesimos(evento.probabilidad) : ""}</button>

<style>
  .tesela {
    display: grid;
    place-items: center;
    aspect-ratio: 1;
    padding: 0;
    border: 0;
    border-radius: var(--radio-tesela);
    background: var(--relleno);
    box-shadow: inset 0 0 0 1px var(--separador);
    font: 600 13px/1 var(--cifras);
    color: var(--tenue);
    cursor: pointer;
    transition: background-color 300ms ease, opacity 200ms ease, filter 300ms ease, transform 140ms var(--salida);
  }
  .tesela:active { transform: scale(0.95); }
  [data-nivel="bajo"] { background: var(--bajo); color: var(--sobre-bajo); box-shadow: inset 0 1px 0 var(--brillo); }
  [data-nivel="medio"] { background: var(--medio); color: var(--sobre-medio); box-shadow: inset 0 1px 0 var(--brillo); }
  [data-nivel="alto"] { background: var(--alto); color: var(--sobre-alto); box-shadow: inset 0 1px 0 var(--brillo); }
  [data-nivel="sin-dato"] { background: transparent; box-shadow: none; outline: 1px dashed var(--relleno-fuerte); outline-offset: -1px; }
  .anterior { opacity: 0.5; filter: saturate(0.3); }
  .atenuada { opacity: 0.16; }
  .reciente { position: relative; z-index: 1; outline: 2px solid var(--tinta); outline-offset: 2px; animation: llegar 260ms var(--salida); }
  .elegida { position: relative; z-index: 2; outline: 3px solid var(--foco); outline-offset: 2px; }

  @keyframes llegar { from { opacity: 0.3; transform: scale(0.9); } }

  @media (hover: hover) and (pointer: fine) {
    .tesela:hover { transform: scale(1.06); }
  }
  @media (max-width: 600px) {
    .tesela { font-size: 10px; }
  }
</style>
