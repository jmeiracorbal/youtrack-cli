# youtrack-cli

[![Python 3.14+](https://img.shields.io/badge/python-3.14+-blue.svg)](https://www.python.org/downloads/)
[![version](https://img.shields.io/badge/version-0.1.0-blue.svg)](https://github.com)
[![powered by uv](https://img.shields.io/badge/powered%20by-uv-FFD43B.svg)](https://docs.astral.sh/uv/)
[![YouTrack](https://img.shields.io/badge/YouTrack-CLI-8B5CF6.svg)](https://www.jetbrains.com/youtrack/)

CLI para YouTrack: listar proyectos, timesheet, tareas asignadas, registrar horas y exportar a Excel.

**Documentation in English:** [README.md](../README.md)

## Requisitos

- Python ≥ 3.14
- Instancia de YouTrack y un [token permanente](https://www.jetbrains.com/help/youtrack/standalone/Manage-Permanent-Token.html)

## Configuración

1. Instalar con [uv](https://docs.astral.sh/uv/):

```bash
uv sync
```

2. Copiar `.env.example` a `.env` y definir:

   - `YOUTRACK_BASE_URL` — p. ej. `https://tu-empresa.youtrack.cloud`
   - `YOUTRACK_TOKEN` — tu token permanente

## Uso

Ejecutar sin argumentos para el menú interactivo:

```bash
uv run youtrack-cli
```

O usar comandos directos:

```bash
uv run youtrack-cli projects
uv run youtrack-cli timesheet --start 2026-02-01 --end 2026-02-07 --group-by week
uv run youtrack-cli tareas
```

### Opciones del menú

1. **Listar proyectos** — Todos los proyectos de YouTrack (id, nombre, short name).
2. **Listar horas (timesheet)** — Work items en un rango de fechas, agrupados por día/semana/mes.
3. **Listar mis tareas** — Tus issues asignadas (por última actualización); eliges una para registrar horas o ver sus horas.
4. **Exportar a Excel** — Exportar todas tus tareas o los datos de timesheet de un rango de fechas.

### Reglas de fechas

- La fecha de fin no puede ser anterior a la de inicio (se muestra error).
- Si la fecha de fin es posterior a hoy, se informa y se usa hoy como fecha de fin.

### Ruta del archivo en la exportación

- Puedes indicar la ruta sin extensión `.xlsx`; se añade al guardar.
