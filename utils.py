import csv
import io
import pandas as pd
from flask import Response
from models import Task

def tasks_to_table(tasks):
    """Transforme une liste de Task en tableau de dictionnaires"""
    return [{
        "ID": t.id,
        "Titre": t.title,
        "Statut": "Terminée" if t.done else "En cours",
        "Créée le": t.created_at.strftime("%d/%m/%Y %H:%M") if t.created_at else "",
        "Deadline": t.deadline.strftime("%d/%m/%Y %H:%M") if t.deadline else ""
    } for t in tasks]

def export_tasks(format, tasks):
    data = tasks_to_table(tasks)
    if not data:
        return Response("Aucune tâche à exporter", status=400)

    if format == "csv":
        output = io.StringIO()
        writer = csv.DictWriter(output, fieldnames=data[0].keys())
        writer.writeheader()
        writer.writerows(data)
        response = Response(output.getvalue(), mimetype="text/csv")
        response.headers["Content-Disposition"] = "attachment; filename=tasks.csv"
        return response

    elif format == "excel":
        df = pd.DataFrame(data)
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine="openpyxl") as writer:
            df.to_excel(writer, index=False, sheet_name="Tâches")
        response = Response(output.getvalue(),
                            mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
        response.headers["Content-Disposition"] = "attachment; filename=tasks.xlsx"
        return response

    else:
        return Response("Format non supporté", status=400)

def build_task_query(filter_status="all", sort_by="date"):
    query = Task.query
    if filter_status == "done":
        query = query.filter_by(done=True)
    elif filter_status == "pending":
        query = query.filter_by(done=False)
    if sort_by == "title":
        query = query.order_by(Task.title.asc())
    elif sort_by == "status":
        query = query.order_by(Task.done.asc())
    else:
        query = query.order_by(Task.created_at.desc())
    return query