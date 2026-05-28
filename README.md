# Agente de Visitas Web

Este proyecto contiene un agente básico para automatizar visitas a una lista de páginas web y simular interacciones humanas ligeras.

## Archivos principales

- `visit_agent.py`: script principal que abre cada URL en un navegador sin cabeza, desplaza la página, clickea enlaces y detecta formularios.
- `sites.json`: lista de páginas a visitar.
- `requirements.txt`: dependencias de Python.

## Notas importantes

- Aumentar el tráfico artificialmente puede violar los términos de servicio de buscadores o sitios web.
- Este script está pensado para pruebas, monitoreo o visitas controladas a sitios propios.

## Instalación

1. Crear y activar un entorno virtual de Python.
2. `pip install -r requirements.txt`
3. `python -m playwright install chromium` (instala Chromium para Playwright)

## Ejecución diaria en Hostinger

Configura una tarea cron en Hostinger para ejecutar el script una vez al día. El script visitará cada URL en `sites.json` y esperará entre 5 y 10 minutos entre cada visita.

Ejemplo de cron:

```
0 2 * * * /usr/bin/python3 /home/usuario/path/visit_agent.py >> /home/usuario/visit_agent.log 2>&1
```

Ajusta la ruta de Python y la ruta del script según tu instalación.

## Configuración de URLs

- Agrega hasta 15 URLs en `sites.json`.
- El agente realizará visitas anónimas a contenido público y simulará comportamiento humano con desplazamiento, movimientos de ratón y clics internos ligeros.
