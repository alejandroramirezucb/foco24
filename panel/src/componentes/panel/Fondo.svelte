<script>
  import { usarPanel } from "../../estado/contexto.js";
  import { proporciones } from "../../lib/estadistica.js";
  import { contarNiveles } from "../../lib/registros.js";

  const panel = usarPanel();

  const NIVELES = ["bajo", "medio", "alto"];
  const BASE = 0.03;
  const RANGO = 0.9;

  let partes = $derived(proporciones(contarNiveles(panel.ultimos.values())));
</script>

<div class="fondo" aria-hidden="true">
  {#each NIVELES as nivel (nivel)}
    <span class="luz" data-nivel={nivel} style:opacity={BASE + partes[nivel] * RANGO}></span>
  {/each}
</div>

<style>
  .fondo {
    position: fixed;
    inset: 0;
    z-index: -1;
    overflow: hidden;
    background: var(--lienzo);
  }
  .luz {
    position: absolute;
    width: 75vmax;
    height: 75vmax;
    border-radius: 50%;
    transition: opacity 1600ms ease;
  }
  [data-nivel="bajo"] {
    top: -30vmax;
    left: -25vmax;
    background: radial-gradient(closest-side, var(--halo-bajo), transparent);
  }
  [data-nivel="medio"] {
    top: -30vmax;
    right: -25vmax;
    background: radial-gradient(closest-side, var(--halo-medio), transparent);
  }
  [data-nivel="alto"] {
    top: -35vmax;
    left: 25vmax;
    background: radial-gradient(closest-side, var(--halo-alto), transparent);
  }
</style>
