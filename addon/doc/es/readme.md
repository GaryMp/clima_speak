# ClimaSpeak — Complemento para NVDA

Complemento para NVDA que anuncia el clima con gestos de teclado, sin abrir el navegador ni otra aplicación.

## Características

- Resumen completo del clima: condición, temperatura, humedad y viento
- Gestos separados para la temperatura y sensación térmica, la condición actual, el viento y la humedad, y la ubicación que se está usando
- Detección automática de la ubicación por IP, o una ciudad configurada manualmente
- Celsius o Fahrenheit
- Sonidos opcionales para cada condición del clima (sol, lluvia, tormenta, nieve, niebla, viento…)
- Anuncios automáticos opcionales, desde cada 15 minutos hasta cada 6 horas
- Resultados guardados en caché durante 10 minutos para evitar consultas repetidas
- Textos del clima en el idioma de NVDA cuando el servicio meteorológico lo admite

## Instalación

1. Descarga el archivo `.nvda-addon` más reciente desde [Releases](https://github.com/GaryMp/clima_speak/releases/latest).
2. Abre el archivo y confirma la instalación en NVDA.
3. Reinicia NVDA cuando te lo pida.

## Configuración

Ve a **menú de NVDA → Preferencias → Opciones → ClimaSpeak** para configurar:

- Ciudad (déjala vacía para la detección automática)
- Unidades de temperatura (Celsius o Fahrenheit)
- Reproducir sonidos del clima
- Intervalo de anuncio automático (desactivado por defecto)

## Gestos

No hay gestos asignados por defecto, para evitar conflictos con otros complementos. Asigna los tuyos en **menú de NVDA → Preferencias → Gestos de entrada → Clima**:

| Acción |
|---|
| Anunciar resumen completo del clima |
| Anunciar temperatura actual |
| Anunciar condición del clima |
| Anunciar velocidad del viento y humedad |
| Anunciar la ubicación que se usa para el clima |

## Requisitos

- NVDA 2019.3 o posterior
- Conexión a internet

## Fuente de datos

Los datos del clima provienen de [wttr.in](https://wttr.in), un servicio gratuito que no requiere cuenta ni clave de API.

## Autor y licencia

Creado por Gary Darío Muñoz Peña ([@GaryMp](https://github.com/GaryMp)).

Licencia Pública General GNU versión 2. Consulta [COPYING.txt](https://github.com/GaryMp/clima_speak/blob/master/COPYING.txt).
