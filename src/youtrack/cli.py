from datetime import date
from pathlib import Path

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from . import (
    GroupBy,
    create_client,
    get_all_projects,
    get_issue_state,
    get_my_issues,
    get_work_items,
    group_by_period,
    issue_work_items_to_entries,
    log_work_item,
    work_items_to_entries,
)
from .export_excel import export_tasks_to_excel, export_timesheet_to_excel

app = typer.Typer(
    name="youtrack-cli",
    help="CLI para YouTrack: listar proyectos, timesheet y más.",
    invoke_without_command=True,
)
console = Console()


def _prompt_date_range() -> tuple[str, str] | None:
    start = typer.prompt("Fecha inicio (YYYY-MM-DD)")
    end = typer.prompt("Fecha fin (YYYY-MM-DD)")
    try:
        start_d = date.fromisoformat(start)
        end_d = date.fromisoformat(end)
    except ValueError:
        console.print("[red]Formato de fecha inválido (use YYYY-MM-DD).[/red]")
        return None
    if end_d < start_d:
        console.print("[red]La fecha de fin no puede ser anterior a la fecha de inicio.[/red]")
        return None
    today = date.today()
    if end_d > today:
        console.print("[yellow]La fecha de fin es posterior a hoy; se usará hoy como último día.[/yellow]")
        end_d = today
        end = end_d.isoformat()
    return (start, end)


def _format_period(period, group_by: GroupBy) -> str:
    if group_by == "week":
        year, week = period
        return f"{year}-W{week:02d}"
    if group_by == "month":
        year, month = period
        return f"{year}-{month:02d}"
    return str(period)


@app.command()
def projects() -> None:
    """Listar proyectos de YouTrack."""
    client = create_client()
    table = Table(title="Proyectos")
    table.add_column("Id", style="cyan")
    table.add_column("Nombre")
    table.add_column("Short name")
    for p in get_all_projects(client):
        table.add_row(p.id or "—", p.name or "—", p.short_name or "—")
    console.print(table)


@app.command()
def tareas() -> None:
    """Listar tareas asignadas a mí (ordenadas por última actualización)."""
    client = create_client()
    issues = get_my_issues(client)
    table = Table(title="Mis tareas (por última actualización)")
    table.add_column("Id", style="cyan")
    table.add_column("Proyecto")
    table.add_column("Estado")
    table.add_column("Resumen")
    for i in issues:
        project = i.project.short_name if i.project else "—"
        table.add_row(
            i.id_readable or i.id or "—",
            project,
            get_issue_state(i),
            (i.summary or "")[:50],
        )
    console.print(table)


@app.command()
def timesheet(
    start: str = typer.Option(..., "--start", "-s", help="Fecha inicio (YYYY-MM-DD)."),
    end: str = typer.Option(..., "--end", "-e", help="Fecha fin (YYYY-MM-DD)."),
    group_by: GroupBy = typer.Option(
        ...,
        "--group-by",
        "-g",
        help="Agrupar horas por: day (día), week (semana), month (mes).",
    ),
) -> None:
    """Listar horas (timesheet) por periodo y proyecto."""
    _run_timesheet(start, end, group_by)


def _run_timesheet(start: str, end: str, group_by: GroupBy) -> None:
    try:
        start_d = date.fromisoformat(start)
        end_d = date.fromisoformat(end)
    except ValueError:
        console.print("[red]Formato de fecha inválido (use YYYY-MM-DD).[/red]")
        return
    if end_d < start_d:
        console.print("[red]La fecha de fin no puede ser anterior a la fecha de inicio.[/red]")
        return
    today = date.today()
    if end_d > today:
        console.print("[yellow]La fecha de fin es posterior a hoy; se usará hoy como último día.[/yellow]")
        end_d = today
        end = end_d.isoformat()
    client = create_client()
    items = get_work_items(client, start_date=start, end_date=end)
    entries = work_items_to_entries(items)
    aggregated = group_by_period(entries, group_by)
    table = Table(title=f"Timesheet {start} — {end}")
    table.add_column("Periodo", style="cyan")
    table.add_column("Proyecto")
    table.add_column("Minutos", justify="right")
    table.add_column("Horas", justify="right")
    for (period, project), minutes in sorted(aggregated.items()):
        hours = minutes / 60
        table.add_row(
            _format_period(period, group_by),
            project,
            str(minutes),
            f"{hours:.2f}",
        )
    console.print(table)


def _run_tareas_flow() -> None:
    client = create_client()
    issues = get_my_issues(client)
    if not issues:
        console.print("[yellow]No hay tareas.[/yellow]")
        console.print()
        return
    while True:
        console.print()
        table = Table(title="Selecciona una tarea (por última actualización)")
        table.add_column("#", style="dim", justify="right")
        table.add_column("Id", style="cyan")
        table.add_column("Proyecto")
        table.add_column("Estado")
        table.add_column("Resumen")
        for idx, i in enumerate(issues, 1):
            project = i.project.short_name if i.project else "—"
            summary = (i.summary or "")[:50]
            table.add_row(str(idx), i.id_readable or i.id or "—", project, get_issue_state(i), summary)
        table.add_row("0", "—", "—", "—", "Volver al menú principal")
        console.print(table)
        sel = typer.prompt("Selecciona una tarea (número)", default="0")
        if sel == "0":
            break
        try:
            n = int(sel)
        except ValueError:
            console.print("[red]Número no válido.[/red]")
            continue
        if n < 1 or n > len(issues):
            console.print("[red]Número no válido.[/red]")
            continue
        issue = issues[n - 1]
        issue_id = issue.id
        if not issue_id:
            console.print("[red]La tarea no tiene id.[/red]")
            continue
        label = issue.id_readable or issue.id or "—"
        while True:
            console.print()
            console.print(Panel(f"{issue.summary or '—'}", title=f"Tarea {label}"))
            console.print("  1  Asignar horas")
            console.print("  2  Listar las horas")
            console.print("  0  Volver a la lista de tareas")
            console.print()
            sub = typer.prompt("Elige una opción", default="0")
            if sub == "0":
                break
            if sub == "1":
                hours_str = typer.prompt("Horas (decimal, ej. 1.5)")
                comment = typer.prompt("Comentario")
                try:
                    hours_val = float(hours_str)
                except ValueError:
                    console.print("[red]Horas no válidas.[/red]")
                    continue
                minutes = int(hours_val * 60)
                if minutes <= 0:
                    console.print("[red]Las horas deben ser mayores que 0.[/red]")
                    continue
                try:
                    log_work_item(client, issue_id, minutes, comment)
                    console.print("[green]Horas asignadas.[/green]")
                except Exception as e:
                    console.print(f"[red]Error: {e}[/red]")
                continue
            if sub == "2":
                console.print("Agrupar por: 1=día, 2=semana, 3=mes")
                g = typer.prompt("Agrupación", default="1")
                group_by: GroupBy = "day" if g == "1" else "week" if g == "2" else "month"
                work_items = client.get_issue_work_items(issue_id=issue_id)
                entries = issue_work_items_to_entries(work_items, label)
                aggregated = group_by_period(entries, group_by)
                hours_table = Table(title=f"Horas — {label}")
                hours_table.add_column("Periodo", style="cyan")
                hours_table.add_column("Minutos", justify="right")
                hours_table.add_column("Horas", justify="right")
                for (period, _), minutes in sorted(aggregated.items()):
                    hours = minutes / 60
                    hours_table.add_row(_format_period(period, group_by), str(minutes), f"{hours:.2f}")
                console.print(hours_table)
                continue
            console.print("[red]Opción no válida.[/red]")
    console.print()


@app.callback()
def callback(ctx: typer.Context) -> None:
    if ctx.invoked_subcommand is not None:
        return
    while True:
        menu_text = (
            "  1  Listar proyectos\n"
            "  2  Listar horas (timesheet)\n"
            "  3  Listar mis tareas\n"
            "  4  Exportar a Excel\n"
            "  q  Salir"
        )
        console.print(Panel(menu_text, title="Opciones disponibles"))
        choice = typer.prompt("Elige una opción", default="1")
        if choice == "q":
            raise typer.Exit(0)
        if choice == "1":
            client = create_client()
            table = Table(title="Proyectos")
            table.add_column("Id", style="cyan")
            table.add_column("Nombre")
            table.add_column("Short name")
            for p in get_all_projects(client):
                table.add_row(p.id or "—", p.name or "—", p.short_name or "—")
            console.print(table)
            console.print()
            continue
        if choice == "2":
            date_range = _prompt_date_range()
            if date_range is None:
                console.print()
                continue
            start, end = date_range
            console.print("Agrupar por: 1=día, 2=semana, 3=mes")
            g = typer.prompt("Agrupación", default="1")
            group_by: GroupBy = "day" if g == "1" else "week" if g == "2" else "month"
            _run_timesheet(start, end, group_by)
            console.print()
            continue
        if choice == "3":
            _run_tareas_flow()
            continue
        if choice == "4":
            _run_export_excel_flow()
            continue
        console.print("[red]Opción no válida.[/red]")


def _run_export_excel_flow() -> None:
    console.print(Panel("  1  Todas las tareas\n  2  Horas agrupadas por tiempo", title="Exportar a Excel"))
    export_choice = typer.prompt("¿Qué exportar?", default="1")
    if export_choice not in ("1", "2"):
        console.print("[red]Opción no válida.[/red]")
        console.print()
        return
    client = create_client()
    if export_choice == "1":
        issues = get_my_issues(client)
        rows = [
            (
                str(i.id_readable or i.id or "—"),
                str(i.project.short_name if i.project else "—"),
                str(get_issue_state(i)),
                (i.summary or "")[:500],
            )
            for i in issues
        ]
        default_path = f"youtrack_tareas_{date.today().isoformat()}"
    else:
        date_range = _prompt_date_range()
        if date_range is None:
            console.print()
            return
        start, end = date_range
        console.print("Agrupar por: 1=día, 2=semana, 3=mes")
        g = typer.prompt("Formato de agrupación", default="1")
        group_by: GroupBy = "day" if g == "1" else "week" if g == "2" else "month"
        items = get_work_items(client, start_date=start, end_date=end)
        entries = work_items_to_entries(items)
        aggregated = group_by_period(entries, group_by)
        rows = []
        for (period, project), minutes in sorted(aggregated.items()):
            hours = round(minutes / 60, 2)
            rows.append((_format_period(period, group_by), project, minutes, hours))
        default_path = f"youtrack_horas_{start}_{end}"
    path = typer.prompt("Ruta del archivo", default=default_path)
    path = path.strip() or default_path
    if not path.endswith(".xlsx"):
        path = path + ".xlsx"
    if not Path(path).is_absolute():
        export_dir = Path("exports")
        export_dir.mkdir(parents=True, exist_ok=True)
        path = str(export_dir / path)
    try:
        if export_choice == "1":
            export_tasks_to_excel(path, rows)
        else:
            export_timesheet_to_excel(path, rows)
        console.print(f"[green]Exportado a {path}[/green]")
    except Exception as e:
        console.print(f"[red]Error al exportar: {e}[/red]")
    console.print()


def main() -> None:
    app()
