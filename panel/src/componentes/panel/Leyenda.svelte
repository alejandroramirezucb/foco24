<script>
  let { umbrales, anteriores = false } = $props();

  let medio = $derived(Math.round(umbrales.medio * 100));
  let alto = $derived(Math.round(umbrales.alto * 100));
  let items = $derived([
    ["bajo", `Bajo, menos de ${medio} %`],
    ["medio", `Medio, ${medio} a ${alto - 1} %`],
    ["alto", `Alto, ${alto} % o más`],
    ...(anteriores ? [["anterior", "De un día anterior"]] : []),
    ["sin-dato", "Sin predicción todavía"],
  ]);
</script>

<ul class="leyenda">
  {#each items as [nivel, texto] (nivel)}
    <li><i data-nivel={nivel} aria-hidden="true"></i>{texto}</li>
  {/each}
</ul>

<style>
  .leyenda { display: flex; flex-wrap: wrap; gap: 6px 16px; margin-top: 16px; font-size: 13px; color: var(--tenue); }
  li { display: inline-flex; align-items: center; gap: 6px; }
  i { width: 12px; height: 12px; border-radius: var(--radio-tesela); box-shadow: inset 0 0 0 1px var(--separador); }
  [data-nivel="bajo"] { background: var(--bajo); }
  [data-nivel="medio"] { background: var(--medio); }
  [data-nivel="alto"] { background: var(--alto); }
  [data-nivel="anterior"] { background: var(--bajo); opacity: 0.5; filter: saturate(0.3); }
  [data-nivel="sin-dato"] { background: var(--relleno); }
</style>
