from openpyxl import Workbook


def export_tasks_to_excel(path: str, rows: list[tuple[str, ...]]) -> None:
    wb = Workbook()
    ws = wb.active or wb.create_sheet()
    ws.title = "Tareas"
    ws.append(("Id", "Proyecto", "Estado", "Resumen"))
    for row in rows:
        ws.append(row)
    wb.save(path)


def export_timesheet_to_excel(path: str, rows: list[tuple[str, ...]]) -> None:
    wb = Workbook()
    ws = wb.active or wb.create_sheet()
    ws.title = "Horas"
    ws.append(("Periodo", "Proyecto", "Minutos", "Horas"))
    for row in rows:
        ws.append(row)
    wb.save(path)
