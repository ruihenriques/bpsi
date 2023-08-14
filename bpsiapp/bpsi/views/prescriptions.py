from django.db import connection

def get_prescribed_drugs_by_nuts2(request):
    # TODO
    
def get_prescribed_drugs_by_district(request):
    # TODO

def get_prescribed_drugs_quantities_and_copayments_by_drugtype(request):
    # TODO

def get_number_of_prescribed_drugs_by_specialty_and_drugtype(request):
    with connection.cursor() as cursor:
        cursor.execute("""#TODO""")
        results = cursor.fetchall()
    return_dict = {}
    for year, drug_type, med_specialty, count in results:
        if year not in return_dict:
            return_dict[year] = {}
        if drug_type not in return_dict[year]:
            return_dict[year][drug_type] = {}
        return_dict[year][drug_type][med_specialty] = count
    return return_dict

def get_number_of_prescribed_users_by_drugtype_and_drug(request):
    with connection.cursor() as cursor:
        cursor.execute("""#TODO""")
        results = cursor.fetchall()
    return_dict = {}
    for year, drug_type, drug, count in results:
        if year not in return_dict:
            return_dict[year] = {}
        if drug_type not in return_dict[year]:
            return_dict[year][drug_type] = {}
        return_dict[year][drug_type][drug] = count
    return return_dict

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