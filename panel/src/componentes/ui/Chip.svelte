<script>
  let { tono = "bajo", titulo, children } = $props();
</script>

<span class="chip" data-tono={tono} title={titulo}>{@render children()}</span>

<style>
  .chip {
    display: inline-flex;
    align-items: center;
    justify-self: start;
    padding: 3px 9px;
    border-radius: 999px;
    font-size: 13px;
    font-weight: 600;
    white-space: nowrap;
    background: var(--bajo);
    color: var(--sobre-bajo);
  }
  [data-tono="medio"] { background: var(--medio); color: var(--sobre-medio); }
  [data-tono="alto"] { background: var(--alto); color: var(--sobre-alto); }
  [data-tono="alerta"] { background: var(--alerta); color: var(--sobre-alerta); }
  [data-tono="tinta"] { background: var(--tinta); color: var(--sobre-tinta); }
  [data-tono="ok"] { background: color-mix(in oklch, var(--ok) 20%, transparent); color: var(--tinta); }
</style>
