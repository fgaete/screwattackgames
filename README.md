# ScrewAttack Games Pipeline

Pipeline de datos que toma un inventario de videojuegos y tecnologia retro y
lo publica de forma automatica en Mercado Libre, Instagram y Facebook,
manteniendo el stock sincronizado entre canales.

> Proyecto personal en desarrollo. Chile, pesos chilenos (CLP).

## El problema

Vender piezas retro en varios canales a mano no escala: cada aviso se escribe
dos o tres veces, los precios se desalinean y lo peor, se vende dos veces la
misma pieza porque cada canal lleva su propio stock.

Como casi todo el inventario retro es **pieza unica**, el riesgo de sobreventa
es permanente. Eso define la arquitectura: una sola fuente de verdad y canales
que solo reflejan lo que esa fuente dice.

## Arquitectura

```mermaid
flowchart LR
    A[Ingesta<br/>planilla / formulario] --> B[(Postgres<br/>bodega central)]
    B --> C[Generacion de contenido<br/>titulo, descripcion, caption]
    C --> D[Mercado Libre]
    C --> E[Instagram]
    C --> F[Facebook]
    D --> G[Sincronizacion de stock]
    E --> G
    F --> G
    G --> B
    B --> H[Metricas<br/>margen, rotacion, conversion]
```

Un item recorre estos estados:

`borrador` -> `listo` -> `publicado` -> `reservado` -> `vendido`

Los publicadores solo toman items en `listo`. Cuando uno se vende en cualquier
canal, pasa a `vendido` y sus demas publicaciones se cierran.

## Decisiones de diseno

| Decision | Por que |
|---|---|
| Postgres como unica fuente de verdad | El riesgo real del negocio es la sobreventa de piezas unicas. Un solo lugar decide el stock. |
| Una fila por unidad fisica, sin columna de stock | En retro casi nada es fungible: dos copias del mismo juego tienen distinta condicion y precio. |
| Postgres y no un data warehouse | El volumen es de cientos de filas, no millones. Un warehouse seria complejidad sin beneficio. |
| Publicadores detras de una interfaz comun | Agregar un canal es escribir una clase. El nucleo no se toca. |
| Sin ORM | El esquema vive en `migrations/` y se lee como SQL. Menos capas que explicar. |
| La planilla manda solo antes de publicar | Una vez que un item esta publicado o vendido, su estado lo controla el pipeline: editar la planilla no puede revivir una pieza ya vendida. |
| Validacion que junta todos los errores | Corriges la planilla de una vez en vez de descubrir un problema por ejecucion. |
| Tabla `pipeline_runs` desde el dia uno | Un pipeline que no se puede auditar no es un pipeline. |
| Secretos solo por variables de entorno | Nada de credenciales en el repositorio, ni en el historial de Git. |

## Estructura

```
migrations/      esquema SQL versionado
src/screwattackgames/
  config.py      carga y valida variables de entorno
  db.py          conexion y bitacora de ejecuciones
  models.py      estructuras de dominio
  content.py     genera titulos, descripciones y captions
  ingest/        lectura, validacion y carga del inventario
  publishers/    un modulo por canal, detras de una interfaz comun
scripts/         puntos de entrada ejecutables
tests/           tests de la logica pura
```

## Puesta en marcha

```bash
git clone <url-del-repo>
cd screwattackgames

python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # macOS / Linux

pip install -r requirements-dev.txt

copy .env.example .env          # Windows
# cp .env.example .env          # macOS / Linux
```

Completa `DATABASE_URL` en `.env`, aplica `migrations/001_initial_schema.sql`
en el editor SQL de Supabase y verifica:

```bash
python scripts/check_setup.py
pytest -q
```

## Estado

- [x] Modelo de datos y migracion inicial
- [x] Generacion de contenido con tests
- [x] Interfaz de publicadores y CI
- [x] Ingesta de inventario desde Google Sheets
- [ ] Carga de fotos a Storage
- [ ] Publicador de Mercado Libre
- [ ] Publicadores de Instagram y Facebook
- [ ] Sincronizacion de stock entre canales
- [ ] Capa de metricas
