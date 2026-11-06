# API externa GDS

Base local:

```text
http://127.0.0.1:8000/api/v1/
```

Base con ngrok:

```text
https://TU-SUBDOMINIO.ngrok-free.dev/api/v1/
```

## Autenticacion

Todas las rutas requieren un token en alguno de estos headers:

```http
Authorization: Bearer TU_TOKEN
```

o:

```http
X-API-Key: TU_TOKEN
```

El token se configura con la variable de entorno `GDS_EXTERNAL_API_TOKEN`.
En desarrollo, si no existe esa variable, el sistema usa `gds-dev-api-token-change-me`.

## Endpoints

```http
GET /api/v1/health/
GET /api/v1/site-surveys/
GET /api/v1/site-surveys/{id}/
GET /api/v1/quote-site-surveys/
GET /api/v1/quote-site-surveys/{id}/
GET /api/v1/quote-site-surveys-entrada/
GET /api/v1/quote-site-surveys-entrada/{id}/
GET /api/v1/reportes/
GET /api/v1/reportes/{id}/
GET /api/v1/search/?q=cliente
GET /api/v1/external/locations/
```

## Filtros

Site surveys:

```text
?cliente=acme
?ciudad=monterrey
?status=validado,apto
?updated_after=2026-07-16
?page=1&limit=25
```

Site surveys para cotizadores externos:

```text
?cotizador=Ramiro
?cliente=acme
?ciudad=monterrey
?pending_only=1
?updated_after=2026-07-16
?page=1&limit=25
```

Este endpoint solo entrega levantamientos con estado `apto`, es decir, liberados para cotizar. Incluye datos de cliente, proyecto, ubicacion, fecha, cotizador asignado, tecnico, materiales sugeridos, servicios propuestos, observaciones de campo y semaforo de dias sin cotizacion. No expone fotografias ni archivos internos.

Formato compatible con el modelo externo `SiteSurveyEntrada`:

```text
GET /api/v1/quote-site-surveys-entrada/
GET /api/v1/quote-site-surveys-entrada/{id}/
```

Usa los mismos filtros que `quote-site-surveys`, pero devuelve campos planos como `origen`, `sistema_origen`, `folio_externo`, `titulo_proyecto`, `cliente_nombre`, `cliente_direccion`, `lat`, `lng`, `materiales_sugeridos`, `servicios_propuestos`, `fotos_json`, `propuestas_json` y `datos_originales_json`, para que el otro sistema pueda mapearlos directamente al modelo `SiteSurveyEntrada`.

Reportes:

```text
?cliente=acme
?tipo_servicio=videovigilancia
?updated_after=2026-07-16
?page=1&limit=25
```

Ubicaciones para mapa externo:

```text
GET /api/v1/external/locations/
```

Este endpoint resume reportes y site surveys con coordenadas para que otro sistema pueda pintarlos en un mapa sin consultar archivos ni evidencias.

## Ejemplos curl

```bash
curl -H "Authorization: Bearer gds-dev-api-token-change-me" \
  -H "ngrok-skip-browser-warning: true" \
  "https://TU-SUBDOMINIO.ngrok-free.dev/api/v1/site-surveys/?status=validado,apto"
```

```bash
curl -H "X-API-Key: gds-dev-api-token-change-me" \
  -H "ngrok-skip-browser-warning: true" \
  "https://TU-SUBDOMINIO.ngrok-free.dev/api/v1/reportes/?limit=10"
```

Ejemplo para el sistema externo de cotizadores:

```bash
curl -H "Authorization: Bearer gds-dev-api-token-change-me" \
  -H "ngrok-skip-browser-warning: true" \
  "https://TU-SUBDOMINIO.ngrok-free.dev/api/v1/quote-site-surveys/?cotizador=Ramiro&pending_only=1"
```

Ejemplo directo para crear registros `SiteSurveyEntrada` en el otro sistema:

```bash
curl -H "Authorization: Bearer gds-dev-api-token-change-me" \
  -H "ngrok-skip-browser-warning: true" \
  "https://TU-SUBDOMINIO.ngrok-free.dev/api/v1/quote-site-surveys-entrada/?cotizador=Ramiro&pending_only=1"
```

La API solo entrega datos generales: cliente, proyecto/servicio, ubicacion, fechas, responsables y timestamps. No expone fotografias, archivos ni notas administrativas.
