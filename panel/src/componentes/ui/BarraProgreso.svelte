<script>
  let { valor, tono = "tinta", minimo = 0 } = $props();

  let escala = $derived(`scaleX(${Math.max(minimo, Math.min(valor, 1))})`);
</script>

<span class="pista" aria-hidden="true">
  <span class="relleno" data-tono={tono} style:transform={escala}></span>
</span>

<style>
  .pista { display: block; height: 6px; border-radius: 999px; background: var(--relleno); overflow: hidden; }
  .relleno { display: block; height: 100%; border-radius: 999px; background: var(--tinta); transform-origin: left; transition: transform 300ms var(--salida); }
  [data-tono="bajo"] { background: var(--luz-bajo); }
  [data-tono="medio"] { background: var(--medio); }
  [data-tono="alto"] { background: var(--alto); }
  [data-tono="tenue"] { background: var(--tenue); }
</style>
