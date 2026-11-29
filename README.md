# Foco 24

Foco 24 responde, para cada zona de unos 55 km del departamento de Santa Cruz (Bolivia), si habrá al menos un foco de fuego en ella mañana, con una probabilidad y un nivel de riesgo. En Bolivia no hay un registro diario de incendios hecho en terreno, así que la respuesta se mide con el sensor que más fuego registra: el VIIRS de NASA (satélite NOAA-20), que observa con píxeles de 375 m y ve casi tres veces más días con fuego que el satélite de referencia del INPE. El proveedor en vivo toma el pronóstico de Open-Meteo, los focos del INPE y los de VIIRS y MODIS de NASA FIRMS, arma un registro por zona cada 4 a 10 segundos y lo envía al servicio, que valida, predice con el modelo serializado y empuja el resultado al panel.

Proyecto final de Machine Learning, Universidad Católica Boliviana. Docente: Ing. Pedro Andres Campos Poveda.

## Cómo correrlo

Con Docker se levantan Postgres, el servicio y el proveedor en un solo paso:

```powershell
docker compose up --build
```

El panel queda en http://localhost:8000. El historial queda en Postgres, en el volumen `base`; el servicio espera a que la base acepte conexiones y el proveedor espera al chequeo de salud del servicio.

Sin Docker:

```powershell
pip install -r requirements-dev.txt
cd panel; npm install; npm run build; cd ..
python -m servicio
python -m proveedor
```

El proveedor va en otra terminal; `--intervalo-min` y `--intervalo-max` fijan cada cuántos segundos envía un registro (4 a 10 por defecto). El servicio carga el modelo vigente de `modelos/`, que viene en el repositorio y se regenera con los notebooks.

La variable `FOCO24_BASE_DE_DATOS` decide dónde se guarda el historial: una ruta de archivo usa SQLite (por defecto `datos/foco24.db`) y una URL `postgresql://` usa Postgres. El servicio conserva los últimos 200 000 registros y borra los más viejos cada 500 envíos; cada registro ocupa cerca de 1,5 KB, así que la tabla no pasa de unos 300 MB.

## Clave de NASA FIRMS

Los focos VIIRS y MODIS piden una clave gratuita de NASA FIRMS (https://firms.modaps.eosdis.nasa.gov/api/map_key/). Se guarda en un archivo `.env` en la raíz del repositorio, que no se sube a git ni entra en la imagen:

```
FIRMS_MAP_KEY=tu_clave
```

Docker Compose la toma de ese archivo y el proveedor la lee de la variable de entorno o del `.env`. Sin clave, el proveedor sigue funcionando: las cuatro variables de FIRMS llegan como faltantes, el servicio las imputa con la mediana del entrenamiento y marca la alerta. Lo mismo pasa si una fuente deja de responder: el proveedor sigue enviando registros mientras tenga el pronóstico y reintenta la fuente caída cada minuto.

## Despliegue en Render

`render.yaml` crea en el plan gratuito un web service con el `Dockerfile` y una base Postgres, y conecta la base con `FOCO24_BASE_DE_DATOS`. En la imagen, `iniciar.sh` arranca el proveedor y el servicio en el mismo contenedor, en el puerto que fija Render (`PORT`). Para crearlo: en Render, New, Blueprint, elegir el repositorio y cargar la clave de NASA FIRMS cuando Render pida `FIRMS_MAP_KEY`. `FOCO24_FUENTE` elige qué corre el proveedor: `real` (por defecto) o `sintetica`, el generador.

Límites del plan gratuito: el servicio se suspende tras 15 minutos sin visitas y tarda cerca de un minuto en volver, y mientras está suspendido el proveedor tampoco envía registros. La base Postgres gratuita tiene 1 GB, no tiene respaldos y vence a los 30 días de creada; Render da 14 días más para pasarla a un plan pago antes de borrarla. Con un registro cada 4 a 10 segundos se generan unos 18 MB por día, y el tope de 200 000 registros mantiene la tabla lejos del giga. `ipAllowList: []` deja la base accesible solo desde la red interna de Render, así que la URL con la contraseña no sirve desde afuera.

## Pruebas

| Comando | Qué prueba |
|---|---|
| `python -m pytest` | Esquema, grilla, variables, servicio, consultas, almacén, umbrales y registro de las fuentes; con `FOCO24_PRUEBA_POSTGRES` apuntando a una base vacía, las mismas pruebas corren sobre Postgres |
| `python -m pytest -m en_vivo` | Que el INPE publique un archivo cada 10 minutos y que Open-Meteo entregue las seis variables del pronóstico |
| `cd panel; npm test` | Con Vitest, las reglas del panel: vigencia de cada fuente, intervalos entre registros, niveles, filtros, tema, fecha del mapa, grupos de variables y calibración del generador |

## Arquitectura

| Pieza | Carpeta | Qué hace |
|---|---|---|
| Dominio | `dominio/` | Esquema de variables, niveles de riesgo, grilla de 0,5°, zonas y rutas |
| Modelo | `modelo/` | Carga la versión vigente del pipeline y explica cada predicción |
| Servicio | `servicio/` | FastAPI: recibe registros, valida, predice, vigila la deriva, guarda en SQLite o Postgres, filtra, exporta y emite por SSE |
| Proveedor | `proveedor/` | Programa aparte: pronóstico de Open-Meteo y focos del INPE y de NASA FIRMS, o un generador sintético; envía un registro cada 4 a 10 s e informa cada consulta a las fuentes |
| Panel | `panel/` | Svelte 5 compilado con Vite; el servicio sirve `panel/dist` |
| Notebooks | `notebooks/` | Construcción del entrenamiento, análisis, modelos y publicación del modelo vigente |
| Herramientas | `herramientas/` | Reconstrucción de las zonas desde el INPE |

El recorrido de un dato: el proveedor hace `POST /api/registros`; el servicio revisa el esquema (faltantes y valores imposibles), predice con el pipeline cargado con joblib, calcula qué variables movieron la probabilidad, compara los últimos 30 datos con el entrenamiento del mismo mes, guarda el evento con su latencia y lo publica en `GET /api/eventos` (Server-Sent Events). Si la conexión se corta, el panel reconecta solo y recarga lo que se perdió.

| Ruta | Uso |
|---|---|
| `GET /api/historial` | Últimos registros, con filtros `provincia`, `nivel` y `zona` |
| `GET /api/historial.csv` | Los mismos filtros, exportados a CSV |
| `GET /api/zonas/ultimas` | Última predicción de cada zona |
| `GET /api/configuracion` | Zonas, variables, umbrales y ficha del modelo |
| `POST /api/fuentes` y `GET /api/fuentes` | El proveedor informa cada consulta a Open-Meteo, al INPE y a NASA FIRMS, y repite el informe cada minuto; el servicio deja de listar una fuente que no informa hace más de 3 minutos, así que el panel muestra solo el proveedor que está corriendo |
| `GET /api/generador` y `PUT /api/generador` | Calibración del generador sintético: el panel la cambia y el proveedor la lee cada 5 segundos |

## Panel

El frontend es Svelte 5 con runas y está separado por responsabilidad:

| Carpeta | Qué contiene |
|---|---|
| `panel/src/lib/` | Módulos puros: cliente HTTP (`api.js`), conexión SSE (`eventos.js`), formatos, etiquetas, reglas sobre registros, estadística, columnas del historial, grupos de variables, opciones de calibración, navegación por teclado, tema claro u oscuro y adjuntos (`{@attach}`) |
| `panel/src/estado/` | `Panel`, el estado reactivo, recibe la API y la conexión por constructor y se comparte con `createContext`; `Proveedor` consulta cada 10 segundos qué fuentes informan y `Generador` guarda la calibración del generador |
| `panel/src/componentes/ui/` | Componentes genéricos sin conocimiento del dominio: Boton, Chip, Icono, Campo, Selector, Segmentado, Modulo, Dato, Cifra, BarraProgreso, Vacio, Codigo |
| `panel/src/componentes/panel/` | Componentes de Foco 24: Barra, Tema, Filtros, Fondo, Mapa, Tesela, Leyenda, Prediccion, Razones, Provincias, Grafico, Sistema, ListaAlertas, Fuentes, Calibracion, DatosRecibidos, Historial |
| `panel/src/estilos/` | Solo tokens de diseño y el reset base; cada componente trae sus estilos encapsulados |

El mapa muestra la probabilidad de cada zona impresa en su tesela y en su título la fecha que se predice; una zona cuya última predicción es de un día anterior queda atenuada. El gráfico pinta las bandas de riesgo medio y alto detrás de los puntos. Al tocar una zona, la última predicción, el gráfico y el historial pasan a ser los de esa zona. Los filtros de provincia y nivel atenúan el mapa y filtran el historial; el botón Exportar CSV descarga exactamente lo filtrado. El módulo Proveedor de datos marca una fuente como atrasada si pasó más de dos periodos sin responder, y Datos del último registro muestra las veintiuna variables tal como llegaron, agrupadas por fuente (clima, INPE, satélites de NASA FIRMS y zona), con las que faltaban o estaban fuera de rango marcadas.

## Datos en vivo

| Variable | Fuente | Cálculo |
|---|---|---|
| Temperatura, humedad mínima, lluvia, viento, sequedad del aire | Open-Meteo, pronóstico de mañana | Valor diario |
| Humedad del suelo | Open-Meteo, de 0 a 7 cm | Promedio diario de mañana |
| Días sin lluvia, lluvia de 7 días | Open-Meteo, 60 días previos | Hasta hoy, umbral de 1 mm |
| Focos hoy y en zonas vecinas | INPE, archivos de 10 minutos de las últimas 24 h | Solo el satélite de referencia AQUA_M-T, como en el histórico |
| Focos de ayer, de 7 días (en la zona y en las vecinas) y días sin foco | INPE, archivos diarios de América del Sur de los 31 días previos | Por día de Bolivia, con el mismo satélite; días sin foco con tope de 30 |
| Focos VIIRS de hoy, su intensidad (FRP) y días sin foco VIIRS | NASA FIRMS, VIIRS del satélite NOAA-20 en tiempo casi real, 31 días | Confianza nominal o alta, por día de Bolivia, alineado con el último pase del INPE |
| Focos de Terra de la noche | NASA FIRMS, MODIS en tiempo casi real, 2 días | Pasada de las 22:30 del mismo día, confianza de 30 o más |
| Mes, latitud y longitud | Fecha predicha y centro de la celda | Fijos por zona |

Cada registro predice el día siguiente al último día con focos del INPE, igual que en el entrenamiento. Desde la tarde, cuando llega la pasada de AQUA, el proveedor ya predice el día siguiente, y la predicción queda completa cerca de la 01:30, cuando FIRMS publica la pasada nocturna de Terra.

Con `--fuente sintetica` el proveedor no consulta a nadie y funciona como generador: cada registro es una fila de la muestra de entrenamiento del modelo vigente (`modelos/<versión>/referencia.csv`) del mismo mes que mañana, con las seis variables del pronóstico variadas al azar en hasta 5 por ciento dentro de los rangos del esquema, y la latitud y la longitud de la zona que toca. Sirve para demostrar la aplicación sin conexión o fuera de la temporada de incendios, con la misma distribución que el entrenamiento.

Con el generador activo, el módulo Proveedor de datos del panel muestra su calibración, que se aplica desde el próximo registro: la temporada (el mes de las filas que toma), el clima (lluvioso, normal, seco o extremo, que suma o resta temperatura, lluvia y días sin lluvia y escala la humedad, la sequedad del aire y el viento, siempre dentro de los rangos del esquema), el fuego de hoy (natural, solo filas sin focos o solo filas con focos), las fallas en los datos (los escenarios de abajo) y el ritmo de envío (8 a 12 s, el normal o 1 a 2 s). Debajo de cada control una línea dice qué hace la opción elegida, y el botón Volver a lo normal restablece todo de un toque, útil para cerrar una demostración.

Para la demostración, `--escenario` altera los registros antes de enviarlos (con el generador es la falla inicial, que después se cambia desde el panel): `faltantes` borra una variable y `atipicos` pone una fuera de rango (en la proporción que fija `--proporcion`, 0,2 por defecto), y `deriva` sube la temperatura máxima medio grado por registro hasta 12 °C, lo que dispara la alerta de deriva. Por ejemplo, `python -m proveedor --fuente sintetica --escenario atipicos --proporcion 0.5`.

`proveedor/variables.py` define estos cálculos una sola vez para que los notebooks construyan el entrenamiento con las mismas reglas, y `proveedor/open_meteo.py` pide las mismas seis variables diarias al pronóstico y al histórico (ERA5). Los archivos diarios ya descargados no se vuelven a pedir. El clima se refresca cada 3 horas, los focos del INPE cada 10 minutos y los de FIRMS cada 30: 129 zonas con 62 días cuestan unas 570 llamadas de Open-Meteo, y refrescar más seguido agotaría el límite diario del plan gratuito.

## Notebooks

Los siete notebooks construyen el entrenamiento con los mismos módulos que usa la aplicación (`proveedor/variables.py`, `proveedor/open_meteo.py`, `dominio/`) y terminan publicando el modelo con `modelo/repositorio.py`. Se ejecutan en orden; cada uno deja en `datos/` lo que necesita el siguiente.

| Notebook | Qué hace | Necesita | Tiempo aproximado |
|---|---|---|---|
| `01_obtencion_y_construccion` | Descarga los focos anuales del INPE, los de VIIRS y MODIS de NASA FIRMS y el clima histórico de Open-Meteo, y arma una fila por zona y día con `proveedor.variables.construir` | Nada | menos de 1 min con la descarga hecha |
| `02_analisis_exploratorio` | Distribuciones, atípicos, correlaciones, relación con el objetivo, persistencia y dependencia temporal | 01 | 1 min |
| `03_preprocesamiento_y_supuestos` | Partición por año, alternativas de preprocesamiento y supuestos de la regresión logística, KNN, SVM y los árboles | 01 | 6 min |
| `04_modelo_lineal` | Regresión logística con búsqueda de penalización, coeficientes, curvas y residuos | 03 | 4 min |
| `05_modelos_no_lineales` | KNN y SVM con búsqueda de hiperparámetros, complejidad y frontera de decisión | 03 y 04 | 12 min |
| `06_bagging_y_boosting` | Árbol base, Random Forest, HistGradientBoosting, XGBoost y AdaBoost, importancias y comparación | 03 | 60 min |
| `07_comparacion_y_seleccion` | Comparación con intervalos, curvas de aprendizaje, umbrales de riesgo y publicación del modelo | 04, 05 y 06 | 6 min |

En Colab, la primera celda instala scikit-learn 1.8.0, clona este repositorio para importar sus módulos y usa `MyDrive/foco24` como carpeta de trabajo; el repositorio tiene que ser público para que el clon funcione. La clave de NASA FIRMS se carga en los secretos de Colab con el nombre `FIRMS_MAP_KEY`. Fuera de Colab la carpeta de trabajo es la raíz del repositorio:

```powershell
pip install -r requirements.txt -r notebooks/requirements.txt
jupyter lab notebooks/
```

El notebook 01 descarga unos 90 MB del INPE, los focos VIIRS y MODIS de 2020 a 2025 de NASA FIRMS en 378 tramos de cinco días cada uno, y pide a Open-Meteo el clima de 43 zonas entre 2021 y 2025 y de otras 43 en 2025. El plan gratuito de Open-Meteo admite 5 000 llamadas por hora y 10 000 por día, y cada ubicación cuenta una llamada por cada 14 días, así que la primera descarga tarda cerca de dos horas. Las respuestas quedan en `datos/crudos/` y no se vuelven a pedir. Las figuras y las cifras de cada notebook quedan en `notebooks/figuras/` y `notebooks/resultados.json`.

## Contrato del modelo

El servicio carga `modelos/<versión>/` según `modelos/actual.txt`: `pipeline.joblib` (imputación, escalado y modelo, entrenado con las columnas de `dominio/esquema.py` en ese orden), `ficha.json` (versión, algoritmo, variables, métricas y origen de los datos) y `referencia.csv` (muestra del entrenamiento para el control de deriva y la explicación de cada predicción).

La ficha también trae los umbrales de riesgo medio y alto. Se eligen en el notebook 07 con la validación cruzada: el medio es la probabilidad más alta que todavía captura el 80 % de los días con foco y el alto es la que maximiza el F1 de todo el año. Viajan con cada versión del modelo y el servicio los usa para asignar el nivel y los entrega al panel en `GET /api/configuracion`. Con `foco24-5` (medio 0,30, alto 0,38), la alerta alta tuvo en 2025 67,2 de precisión, 68,1 de sensibilidad y 67,7 de F1, y la calibración fue 98,1 sobre 100.

## Zonas

`datos/zonas.json` tiene 129 celdas de 0,5° con focos del INPE (satélite de referencia) entre 2003 y 2025 en Santa Cruz: las que suman al menos 150 focos cruceños o, con al menos 20, son mayoría cruceña. En Bolivia la columna municipio del INPE trae la provincia. Se reconstruye con `python -m herramientas.zonas_inpe`.
