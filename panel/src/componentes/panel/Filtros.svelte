<script>
  import Boton from "../ui/Boton.svelte";
  import Icono from "../ui/Icono.svelte";
  import Segmentado from "../ui/Segmentado.svelte";
  import Selector from "../ui/Selector.svelte";
  import { usarPanel } from "../../estado/contexto.js";
  import { NIVELES_CORTOS } from "../../lib/etiquetas.js";

  const panel = usarPanel();

  const NIVELES = [
    { valor: "", texto: "Todos" },
    ...["alto", "medio", "bajo"].map((nivel) => ({ valor: nivel, texto: NIVELES_CORTOS[nivel], nivel })),
  ];

  const ordenar = (a, b) => a.localeCompare(b, "es");

  let provincias = $derived([
    { valor: "", texto: "Todas las provincias" },
    ...[...new Set(panel.config.zonas.flatMap((zona) => zona.provincias))]
      .sort(ordenar)
      .map((provincia) => ({ valor: provincia, texto: provincia })),
  ]);

  let zonas = $derived([
    { valor: "", texto: "Todas las zonas" },
    ...panel.config.zonas
      .filter((zona) => !panel.filtro.provincia || zona.provincias.includes(panel.filtro.provincia))
      .map((zona) => ({ valor: zona.id, texto: `${zona.id} · ${zona.provincia}` })),
  ]);
</script>

<div class="filtros" role="toolbar" aria-label="Filtros del panel">
  <Selector etiqueta="Provincia" opciones={provincias} valor={panel.filtro.provincia}
            alCambiar={(provincia) => panel.filtrar({ provincia })} />
  <Segmentado etiqueta="Nivel de riesgo" opciones={NIVELES} valor={panel.filtro.nivel}
              alCambiar={(nivel) => panel.filtrar({ nivel })} />
  <Selector etiqueta="Zona (o tócala en el mapa)" opciones={zonas} valor={panel.filtro.zona}
            alCambiar={(zona) => panel.filtrar({ zona })} />
  <div class="acciones">
    <Boton disabled={!panel.filtroActivo} onclick={() => panel.limpiar()}>Quitar filtros</Boton>
    <Boton variante="primario" href={panel.exportacion} download>
      <Icono nombre="descargar" />Exportar CSV
    </Boton>
  </div>
</div>

<style>
  .filtros {
    grid-area: filt;
    position: sticky;
    top: 68px;
    z-index: 20;
    display: flex;
    flex-wrap: wrap;
    align-items: end;
    gap: 12px 20px;
    padding: 12px 14px;
    border: 1px solid var(--contorno);
    border-radius: var(--radio);
    background: var(--vidrio);
    -webkit-backdrop-filter: var(--desenfoque);
    backdrop-filter: var(--desenfoque);
    box-shadow: var(--relieve);
  }
  .acciones { display: flex; gap: 8px; margin-left: auto; }

  @media (max-width: 900px) {
    .filtros { position: static; }
  }

  @media (max-width: 600px) {
    .filtros { display: grid; grid-template-columns: minmax(0, 1fr); }
    .acciones { display: grid; grid-template-columns: 1fr 1fr; margin-left: 0; }
  }
</style>
