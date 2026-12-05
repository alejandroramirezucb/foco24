<script>
  let { nombre, tamano = 14 } = $props();

  const TRAZOS = {
    chevron: "M4 6l4 4 4-4",
    mas: "M8 3v10M3 8h10",
    menos: "M3 8h10",
    encuadrar: "M2.5 6V2.5H6M10 2.5h3.5V6M13.5 10v3.5H10M6 13.5H2.5V10",
    ajustes: "M2 4.5h12M2 11.5h12M5.5 2.5v4M10.5 9.5v4",
    actividad: "M1.5 8h3l2-5 3 10 2-5h3",
    check: "M3.5 8.5l3 3L12.5 5",
    cerrar: "M4.5 4.5l7 7M11.5 4.5l-7 7",
    descargar: "M8 2.5v8M4.5 7.5L8 11l3.5-3.5M3 13.5h10",
    luna: "M13.5 9.6A5.75 5.75 0 1 1 6.4 2.5a4.6 4.6 0 0 0 7.1 7.1z",
    sol: "M8 5.25a2.75 2.75 0 1 1 0 5.5a2.75 2.75 0 1 1 0-5.5zM8 1.25v1.5M8 13.25v1.5M1.25 8h1.5M13.25 8h1.5M3.2 3.2l1.05 1.05M11.75 11.75l1.05 1.05M3.2 12.8l1.05-1.05M11.75 4.25l1.05-1.05",
  };
</script>

<svg width={tamano} height={tamano} viewBox="0 0 16 16" aria-hidden="true">
  <path d={TRAZOS[nombre]} />
</svg>

<style>
  svg { flex: none; }
  path {
    fill: none;
    stroke: currentColor;
    stroke-width: 1.7;
    stroke-linecap: round;
    stroke-linejoin: round;
  }
</style>
