import re

def sql_to_mongo(sql_query: str) -> dict:
    sql_query = sql_query.strip().rstrip(';')

    # Extract SELECT fields
    select_match = re.search(r"SELECT\s+(.*?)\s+FROM", sql_query, re.IGNORECASE)
    if not select_match:
        raise ValueError("Invalid SQL query: missing SELECT clause.")
    select_fields = [field.strip() for field in select_match.group(1).split(",")]

    # Extract collection/table name
    from_match = re.search(r"FROM\s+([a-zA-Z0-9_]+)", sql_query, re.IGNORECASE)
    if not from_match:
        raise ValueError("Invalid SQL query: missing FROM clause.")
    collection = from_match.group(1)

    # Extract WHERE clause
    where_match = re.search(r"WHERE\s+(.*?)\s*(ORDER BY|LIMIT|$)", sql_query, re.IGNORECASE)
    filter_dict = {}
    if where_match:
        conditions = where_match.group(1)
        condition_parts = re.split(r'\s+AND\s+', conditions, flags=re.IGNORECASE)
        for cond in condition_parts:
            cond = cond.strip()
            match = re.match(r"(\w+)\s*(=|!=|<>|>=|<=|>|<)\s*(.+)", cond)
            if match:
                field, op, value = match.groups()
                try:
                    value = eval(value)
                except:
                    value = value.strip("'\"")
                mongo_op = {
                    "=": value,
                    "!=": {"$ne": value},
                    "<>": {"$ne": value},
                    ">": {"$gt": value},
                    "<": {"$lt": value},
                    ">=": {"$gte": value},
                    "<=": {"$lte": value}
                }[op]
                if isinstance(mongo_op, dict):
                    filter_dict[field] = mongo_op
                else:
                    filter_dict[field] = mongo_op

    # Extract ORDER BY
    order_by = None
    order_match = re.search(r"ORDER BY\s+(\w+)\s*(ASC|DESC)?", sql_query, re.IGNORECASE)
    if order_match:
        field = order_match.group(1)
        direction = order_match.group(2)
        order_by = (field, -1 if direction and direction.upper() == "DESC" else 1)

    # Extract LIMIT
    limit = None
    limit_match = re.search(r"LIMIT\s+(\d+)", sql_query, re.IGNORECASE)
    if limit_match:
        limit = int(limit_match.group(1))

    # Build MongoDB query
    mongo_query = {
        "collection": collection,
        "filter": filter_dict if filter_dict else {},
        "projection": {field: 1 for field in select_fields}
    }

    if order_by:
        mongo_query["sort"] = [order_by]
    if limit is not None:
        mongo_query["limit"] = limit

    return mongo_query
