<div align="center">

# Foco24

**Alerta temprana de focos de fuego por zona en el departamento de Santa Cruz, Bolivia**

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.116-009688?logo=fastapi&logoColor=white)
![XGBoost](https://img.shields.io/badge/XGBoost-3.4-EB5E28)
![Svelte](https://img.shields.io/badge/Svelte-5-FF3E00?logo=svelte&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)

[Aplicación en vivo](https://foco24.onrender.com) · [Informes y exposición](https://github.com/alejandroramirezucb/foco24/releases) · [Notebooks](notebooks/) · [Inicio rápido](#inicio-rápido) · [Despliegue](#despliegue-en-render)

</div>

---

## Resumen

Foco24 estima, para cada una de las 129 zonas de 0,50° de Santa Cruz, la probabilidad de que mañana haya al menos un foco de fuego detectado por VIIRS (NASA FIRMS, satélite NOAA-20), y la traduce en un nivel de riesgo bajo, medio o alto. Un proveedor reúne el clima de Open-Meteo y los focos del INPE y de NASA FIRMS, el servicio predice con un modelo XGBoost serializado y el panel muestra el resultado en vivo.

En la prueba de 2025 el modelo `foco24-5` obtuvo una PR AUC de 0,76, contra 0,45 de la persistencia. Con casi la misma cantidad de zonas en alerta por día que la regla de mirar el mapa de focos de hoy, cubrió 1 800 días-zona con fuego contra 1 570 e hizo 877 alertas sin fuego contra 1 082. El release trae el informe técnico, el informe ejecutivo y las diapositivas de la exposición.

## Arquitectura

```mermaid
flowchart LR
    A[Open-Meteo] --> P
    B[INPE] --> P
    C[NASA FIRMS] --> P
    P[proveedor] -- POST /api/registros --> S[servicio FastAPI]
    S --> M[(modelo joblib)]
    S --> D[(SQLite o Postgres)]
    S -- SSE /api/eventos --> W[panel Svelte]
    P -- POST /api/focos --> S
    W -- PUT /api/generador --> S
```

| Componente | Responsabilidad |
|---|---|
| `proveedor` | Consulta cada fuente en segundo plano con su propio calendario y envía un registro por zona cada 4 a 10 s con la última respuesta de cada una, sin esperar a las demás |
| `servicio` | Valida el esquema, predice, explica la predicción, vigila la deriva, guarda el historial y lo difunde por SSE |
| `panel` | Mapa de Santa Cruz con el riesgo por zona y los focos de las últimas 24 h, última predicción, historial filtrable, estado de las fuentes y control del generador |

## Estructura del repositorio

```text
foco24/
├── dominio/             Esquema de variables, niveles de riesgo, grilla, zonas y rutas
├── modelo/              Carga de la versión vigente y explicación de cada predicción
├── modelos/
│   ├── actual.txt       Versión que carga el servicio
│   └── foco24-5/        pipeline.joblib, ficha.json y referencia.csv
├── proveedor/           Clientes de Open-Meteo, INPE y NASA FIRMS, generador sintético y escenarios
├── servicio/            API FastAPI, almacén SQLite o Postgres, difusor SSE y vigía de deriva
├── panel/
│   ├── src/lib/         Módulos puros: API, SSE, formatos y reglas
│   ├── src/estado/      Estado reactivo compartido con createContext
│   ├── src/componentes/ ui/ (genéricos) y panel/ (del dominio)
│   └── pruebas/         Pruebas con Vitest
├── notebooks/           Siete notebooks, figuras y resultados.json
├── tests/               Pruebas con pytest
├── herramientas/        Zonas desde el INPE, contorno del departamento y mediciones del informe
├── datos/zonas.json     Las 129 zonas; el resto de datos/ se genera y no se versiona
├── Dockerfile           Imagen con el panel compilado y los dos procesos
├── compose.yaml         Postgres, servicio y proveedor
└── render.yaml          Blueprint para Render
```

## Requisitos

- Python 3.12 y Node.js 22, o Docker con Compose.
- Opcional: una clave gratuita de [NASA FIRMS](https://firms.modaps.eosdis.nasa.gov/api/map_key/). Sin ella, las cuatro variables de FIRMS llegan como faltantes, el servicio las imputa y marca la alerta.

La clave va en un archivo `.env` en la raíz, que no se versiona:

```dotenv
FIRMS_MAP_KEY=tu_clave
```

## Inicio rápido

### Con Docker

```powershell
docker compose up --build
```

El panel queda en http://localhost:8000. Compose levanta Postgres, el servicio y el proveedor en ese orden; cada uno espera el chequeo de salud del anterior y los tres se reinician solos si se caen.

### Sin Docker

```powershell
pip install -r requirements-dev.txt
```

```powershell
cd panel; npm install; npm run build; cd ..
```

En una terminal:

```powershell
python -m servicio
```

En otra terminal:

```powershell
python -m proveedor
```

Para trabajar en el panel con recarga en caliente, `npm run dev` dentro de `panel/` levanta Vite en http://localhost:5173 y redirige `/api` al servicio.

### Modo demostración

El generador sintético no consulta ninguna fuente: toma filas del entrenamiento del mismo mes con las 21 variables del modelo, incluidas las de Open-Meteo, INPE y FIRMS. El proveedor mantiene las dos fuentes listas y el botón de datos de la barra superior elige entre datos reales y simulados sin reiniciar nada; cada registro guarda su origen. Con datos simulados, ese mismo panel ofrece cuatro escenarios listos (día típico, temporada de incendios, época de lluvias y datos con fallas), el ritmo de envío, un ajuste a mano de temporada, clima, fuego y fallas, y el resumen de lo que predijo el modelo desde el último cambio.

```powershell
python -m proveedor --fuente sintetica
```

```powershell
python -m proveedor --fuente sintetica --escenario atipicos --proporcion 0.5
```

| Escenario | Efecto |
|---|---|
| `normal` | Registros sin alterar |
| `faltantes` | Borra una variable en la proporción indicada |
| `atipicos` | Pone una variable fuera de rango en la proporción indicada |
| `deriva` | Sube la temperatura máxima medio grado por registro, hasta 12 °C, y dispara la alerta de deriva |

## Configuración

| Variable de entorno | Por defecto | Uso |
|---|---|---|
| `FIRMS_MAP_KEY` | sin definir | Clave de NASA FIRMS |
| `FOCO24_BASE_DE_DATOS` | `datos/foco24.db` | Una ruta usa SQLite; una URL `postgresql://` usa Postgres |
| `FOCO24_FUENTE` | `real` | `real` o `sintetica` |
| `FOCO24_PRUEBA_POSTGRES` | sin definir | URL de una base vacía para correr las pruebas sobre Postgres |
| `PORT` | `8000` | Puerto de la imagen de Docker (lo fija Render) |

| Comando | Opción | Por defecto |
|---|---|---|
| `python -m servicio` | `--host`, `--puerto` | `127.0.0.1`, `8000` |
| `python -m proveedor` | `--fuente` | `real` |
| | `--servicio` | `http://127.0.0.1:8000` |
| | `--intervalo-min`, `--intervalo-max` | `4`, `10` segundos |
| | `--escenario`, `--proporcion` | `normal`, `0.2` |

El servicio conserva los últimos 50 000 registros, cerca de 70 MB, para caber con holgura en los 500 MB del plan gratis de Supabase. Guarda también la última respuesta de Open-Meteo, así que un reinicio o un despliegue con menos de 3 h desde la última consulta no gasta cupo, y si Open-Meteo falla usa esa respuesta mientras incluya el pronóstico de mañana. En la imagen de Docker, `iniciar.sh` vuelve a arrancar el proveedor 10 s después de que se detenga, y el workflow `despertar.yml` consulta la página cada 10 min para que el plan gratis de Render no la suspenda.

El proveedor consulta cada fuente en un hilo aparte y en paralelo, así que una fuente lenta no frena el envío de registros. Al arrancar espera una primera respuesta de todas, entre 30 y 50 s, y después cada registro usa la última respuesta de cada fuente.

| Fuente | Consulta cada | Qué aporta |
|---|---|---|
| Open-Meteo | 3 h | Pronóstico y 60 días de clima de las 129 zonas |
| INPE | 10 min | Focos de las últimas 24 h y 30 días de historia; también los puntos del mapa |
| NASA FIRMS, VIIRS | 30 min | Focos y potencia de NOAA-20 de 31 días |
| NASA FIRMS, MODIS | 30 min | Focos nocturnos de Terra |

El contorno del mapa sale de los límites de provincias de [geoBoundaries](https://www.geoboundaries.org/) (BOL ADM2, dominio público). Para regenerarlo se descarga `geoBoundaries-BOL-ADM2_simplified.geojson` y se corre `python -m herramientas.contorno_santa_cruz <archivo>`, que escribe `panel/src/lib/santa_cruz.json`. Con el mismo archivo, `python -m herramientas.provincias_oficiales <archivo>` asigna a cada zona de `datos/zonas.json` todas las provincias oficiales que cubren al menos el 5 % de su celda; la principal es la de más superficie.

## Mediciones del informe fuera de los notebooks

Estas tres herramientas leen `datos/particiones.joblib` y `datos/candidatos/xgboost.joblib`, que generan los notebooks, e imprimen el resultado en JSON; con una ruta como argumento también lo guardan.

| Comando | Qué mide |
|---|---|
| `python -m herramientas.medir_impacto` | Alerta alta frente a la regla del mapa de hoy en 2025, con la misma carga diaria y por mes |
| `python -m herramientas.medir_pronostico` | Efecto de usar el pronóstico de Open-Meteo del día anterior (Previous Runs API) en lugar del clima observado en 2025 |
| `python -m herramientas.medir_terra_validacion` | Aporte de `terra_noche` en la validación por año, sin mirar 2025 |

## API

| Método y ruta | Uso |
|---|---|
| `POST /api/registros` | Recibe un registro del proveedor, lo valida y devuelve la predicción |
| `GET /api/eventos` | Flujo SSE de predicciones |
| `GET /api/historial` | Últimos registros, con filtros `provincia` (todas las zonas que la cubren), `nivel` y `zona` |
| `GET /api/historial.csv` | Los mismos filtros, en CSV |
| `GET /api/zonas/ultimas` | Última predicción de cada zona |
| `GET /api/configuracion` | Zonas, variables, umbrales y ficha del modelo |
| `GET /api/estado` | Chequeo de salud |
| `GET`, `POST /api/fuentes` | Estado de cada consulta a las fuentes |
| `GET`, `POST /api/focos` | Focos del INPE de las últimas 24 h dentro de las zonas, para el mapa |
| `GET`, `PUT /api/generador` | Calibración del generador sintético |

## Notebooks

Se ejecutan en orden. Cada uno deja en `datos/` lo que necesita el siguiente, sus figuras en `notebooks/figuras/` y sus cifras en `notebooks/resultados.json`.

| Notebook | Contenido | Tiempo |
|---|---|---|
| `01_obtencion_y_construccion` | Descarga de INPE, NASA FIRMS y Open-Meteo y construcción del dataset por zona y día | ~2 h la primera vez, menos de 1 min después |
| `02_analisis_exploratorio` | Distribuciones, atípicos, correlaciones y dependencia temporal | 1 min |
| `03_preprocesamiento_y_supuestos` | Partición por año, preprocesamiento y supuestos de cada modelo | 6 min |
| `04_modelo_lineal` | Regresión logística | 4 min |
| `05_modelos_no_lineales` | KNN y SVM | 12 min |
| `06_bagging_y_boosting` | Árbol, Random Forest, HistGradientBoosting, XGBoost y AdaBoost | 60 min |
| `07_comparacion_y_seleccion` | Comparación, umbrales de riesgo y publicación del modelo | 6 min |

En local:

```powershell
pip install -r requirements.txt -r notebooks/requirements.txt
```

```powershell
jupyter lab notebooks/
```

En Google Colab, la primera celda clona este repositorio y usa `MyDrive/foco24` como carpeta de trabajo. La clave de NASA FIRMS se carga en los secretos de Colab como `FIRMS_MAP_KEY`. Las descargas quedan en `datos/crudos/` y no se repiten.

## Modelo publicado

El servicio carga, al arrancar, la carpeta que indica `modelos/actual.txt`:

| Archivo | Contenido |
|---|---|
| `pipeline.joblib` | Imputación y XGBoost, con las columnas de `dominio/esquema.py` en ese orden |
| `ficha.json` | Versión, variables, hiperparámetros, umbrales de riesgo y métricas |
| `referencia.csv` | Muestra del entrenamiento para el control de deriva, la explicación de cada predicción y el generador |

El notebook 07 publica cada versión nueva en su propia carpeta y actualiza `actual.txt`.

## Pruebas

| Comando | Alcance |
|---|---|
| `python -m pytest` | Dominio, proveedor y servicio |
| `python -m pytest -m en_vivo` | Respuesta real del INPE y de Open-Meteo |
| `cd panel; npm test` | Reglas del panel, con Vitest |

## Despliegue en Render

La aplicación publicada está en https://foco24.onrender.com.

`render.yaml` crea un web service con el `Dockerfile`; el registro vive en Postgres de [Supabase](https://supabase.com/). En Render se elige **New → Blueprint**, luego este repositorio, y se cargan las variables que pide: `FOCO24_BASE_DE_DATOS` con la cadena del *Session pooler* de Supabase (puerto 5432, IPv4) y `FIRMS_MAP_KEY`. El *Transaction pooler* (puerto 6543) no sirve porque psycopg usa sentencias preparadas. En la imagen, `iniciar.sh` arranca el proveedor y el servicio en el mismo contenedor.

Cada `git push` a `main` corre `.github/workflows/ci.yml`: pruebas del panel, compilación, pruebas del servicio sobre SQLite y sobre Postgres, y construcción de la imagen. Render despliega solo si todas pasan (`autoDeployTrigger: checksPass`).

En el plan gratuito el servicio se suspende tras 15 minutos sin visitas; el workflow `despertar.yml` lo evita consultándolo cada 10 min. El plan gratuito de Supabase tiene 500 MB y pausa el proyecto tras 7 días sin actividad.

## Autoría

Proyecto final de Machine Learning, Universidad Católica Boliviana.
Estudiante: Alejandro Ramírez Vallejos · Docente: Ing. Pedro Andres Campos Poveda
