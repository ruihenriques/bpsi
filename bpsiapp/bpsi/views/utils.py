from django.db.models import Sum
from django.http import JsonResponse
import json

metrics_to_float = {"sum_prescribed_ddds", "sum_dispensed_ddds", "sum_regular_price", "sum_copayment"}

# Left here in case it comes in handy
def build_query(columns, tables, group_by=None, order_by=None):
    """
    Args:
        columns: Iterable of columns to return
        tables: Iterable of tuples with tables to lookup.
            The first entry must contain only the table name.
            Each of the remaining tuples must contain the join class,
            the table name, and optionally the join condition.
        group_by: Iterable of columns to group by. Defaults to None.
        order_by: Iterable of columns that set table ordering. Defaults to None.
    """
    assert len(columns) > 0
    query = "SELECT " + ", ".join(columns) + "\n"
    assert len(tables) > 0 and len(tables[0]) == 1
    query += "FROM " + tables[0] + "\n"
    for table in tables:
        query += " ".join(table[:1]) # Add join class and table name
        if len(table) == 3:
            query += " ON " + table[2] # Add join condition
        query += "\n"
    if group_by is not None:
        query += "GROUP BY " + ", ".join(group_by) + "\n"
    if order_by is not None:
        query += "ORDER BY " + ", ".join(order_by) + "\n"
    return query

def request_has_body(request):
    return request.body not in (None, b"{}")

def get_table_content(request, table, possible_variables, possible_metrics, additional_possible_filters=None, aggregate=False):
    
    objects = table.objects.all()
    
    if not request_has_body(request):
        return JsonResponse(list(objects.values()), safe=False)
    
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON"}, status=400)
    
    possible_filters = possible_variables.union(possible_metrics)
    if additional_possible_filters is not None:
        possible_filters = possible_filters.union(additional_possible_filters)
        
    # Ensure that the request is valid
    if "filters" in data:
        
        filtered_fields = [field.split("__")[0] for field in data["filters"]]
        
        if len(filtered_fields) != len(set(filtered_fields) & possible_filters):
            return JsonResponse({"error": f"Invalid filters: {[filter for filter in filtered_fields if filter not in possible_filters]}. The appropriate filters are {possible_filters}."}, status=400)
        
        if "municipality" in filtered_fields and \
           "district" not in filtered_fields:
            return JsonResponse({"error": "Invalid filters. Municipality must be paired up with district!"}, status=400)
    
        for filter in data["filters"]:
            filter_name = filter
            if "__" not in filter:
                filter_name += "__in"
            print(filter_name, type(data["filters"][filter]))
            if "__in" in filter_name and type(data["filters"][filter]) not in [list, tuple]:
                data["filters"][filter] = [data["filters"][filter]]
            objects = objects.filter(**{filter_name: data["filters"][filter]})
            
    columns = []
    
    if "variables" in data:
        
        if len(set(data["variables"])) != len(set(data["variables"]) & possible_variables):
            return JsonResponse({"error": f"Invalid variables: {[variable for variable in data["variables"] if variable not in possible_variables]}. The appropriate variables are " + str(possible_variables)}, status=400)

        if "municipality" in data["variables"] and \
           "district" not in data["variables"]:
            return JsonResponse({"error": "Invalid variables. Municipality must be paired up with district!"}, status=400)
        
        columns += data["variables"]
    else:
        columns += list(possible_variables)
        
    if "metrics" in data:
        if aggregate:
            objects = objects.values(*columns)
            for metrics in data["metrics"]:
                objects = objects.annotate(**{metrics: Sum(metrics)})
                
            objects = list(objects)
            for object in objects:
                for metric in set(data["metrics"]) & set(metrics_to_float):
                    object[metric] = float(object[metric])
                    
            return JsonResponse(objects, safe=False)
        
        if len(data["metrics"]) != len(set(data["metrics"]) & possible_metrics):
            return JsonResponse({"error": "Invalid metrics"}, status=400)
        
        columns += data["metrics"]
    else:
        columns += list(possible_metrics)
        
    if "order_by" in data:
        order_by_names = [x[0] for x in data["order_by"]]
        if len(order_by_names) != len(set(order_by_names) & possible_variables.union(possible_metrics)):
            return JsonResponse({"error": "Invalid order_by"}, status=400)
        order_by_values = [x[0] if x[1] else f"-{x[0]}" for x in data["order_by"]]
        objects = objects.order_by(*order_by_values)
              
    return JsonResponse(list(objects.values(*columns)), safe=False)

def get_top_polypharmacy_combinations(request, table, variable, possible_filters):
    
    objects = table.objects.all()
    
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON"}, status=400)
    
    if not request_has_body(request):
        return JsonResponse(list(objects.values()), safe=False)
    
    # Ensure that the request is valid
    if "filters" in data:
        
        if len(data["filters"]) != len(set(data["filters"]) & possible_filters):
            return JsonResponse({"error": f"Invalid filters: {[filter for filter in data["filters"] if filter not in possible_filters]}. The appropriate filters are {possible_filters}."}, status=400)
        
        data["filters"]["count_" + variable + "__gte"] = 2
        
        for filter in data["filters"]:
            filter_name = filter
            if "__" not in filter:
                filter_name += "__in"
            print(filter_name, type(data["filters"][filter]))
            if "__in" in filter_name and type(data["filters"][filter]) not in [list, tuple]:
                data["filters"][filter] = [data["filters"][filter]]
            objects = objects.filter(**{filter_name: data["filters"][filter]})
    
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse(list(objects.order_by("-event_count").values("event_count", variable)), safe=False)
    
    if "limit" in data:
        return JsonResponse(list(objects.order_by("-event_count")[:data["limit"]].values("event_count", variable)), safe=False)

    return JsonResponse(list(objects.order_by("-event_count").values("event_count", variable)), safe=False)