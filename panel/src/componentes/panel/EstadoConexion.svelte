<script>
  import { CONEXIONES } from "../../lib/etiquetas.js";

  let { estado } = $props();

  let atencion = $derived(estado === "silencio" || estado === "reconectando");
</script>

<span class={["conexion", { atencion, vivo: estado === "en-vivo" }]}>
  <span class="punto" aria-hidden="true"></span>{CONEXIONES[estado]}
</span>

<style>
  .conexion { display: inline-flex; align-items: center; gap: 8px; }
  .punto { width: 9px; height: 9px; border-radius: 50%; background: var(--tenue); }
  .vivo .punto { background: var(--tinta); box-shadow: 0 0 0 3px var(--relleno-fuerte); }
  .atencion { color: var(--alerta); }
  .atencion .punto { background: var(--alerta); }
</style>
