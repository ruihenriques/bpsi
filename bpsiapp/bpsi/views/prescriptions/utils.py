from django.db import connection
from django.db.models import Count, Sum
from bpsi.models import PrescriptionMetricsView

def get_prescriptions_info(filters=None, columns=None, group_by=None):
    prescriptions = PrescriptionMetricsView.objects
    if filters is not None:
        prescriptions = prescriptions.filter(*filters)
    if columns is not None:
        prescriptions = prescriptions.values(*columns)
    return list(prescriptions.annotate(total=Sum(*group_by)).order_by("-count"))

# Left here in case it comes in handy
def build_query(columns, tables, group_by=None, order_by=None):
    """
    Args:
        columns: Iterable of columns to return
        tables: Iterable of tuples with tables to lookup.
            The first entry must contain only the table name.
            Each of the remaining tuples must contain the join type,
            the table name, and optionally the join condition.
        group_by: Iterable of columns to group by. Defaults to None.
        order_by: Iterable of columns that set table ordering. Defaults to None.
    """
    assert len(columns) > 0
    query = "SELECT " + ", ".join(columns) + "\n"
    assert len(tables) > 0 and len(tables[0]) == 1
    query += "FROM " + tables[0] + "\n"
    for table in tables:
        query += " ".join(table[:1]) # Add join type and table name
        if len(table) == 3:
            query += " ON " + table[2] # Add join condition
        query += "\n"
    if group_by is not None:
        query += "GROUP BY " + ", ".join(group_by) + "\n"
    if order_by is not None:
        query += "ORDER BY " + ", ".join(order_by) + "\n"
    return query