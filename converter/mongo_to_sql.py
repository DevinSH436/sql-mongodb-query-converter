def mongo_to_sql(mongo_query):
    table = mongo_query.get("find")
    filter_ = mongo_query.get("filter", {})
    projection = mongo_query.get("projection", {})
    sort = mongo_query.get("sort", {})
    limit = mongo_query.get("limit")

    # SELECT
    if projection:
        fields = [k for k, v in projection.items() if v == 1]
        select = f"SELECT {', '.join(fields)}"
    else:
        select = "SELECT *"

    # FROM
    from_ = f"FROM {table}"

    # WHERE
    where = ""
    if filter_:
        clauses = []
        for k, v in filter_.items():
            if isinstance(v, dict):
                for op, val in v.items():
                    if op == "$gt": clauses.append(f"{k} > {val}")
                    elif op == "$lt": clauses.append(f"{k} < {val}")
                    elif op == "$eq": clauses.append(f"{k} = {val}")
            else:
                clauses.append(f"{k} = {v}")
        where = "WHERE " + " AND ".join(clauses)

    # ORDER BY
    order_by = ""
    if sort:
        parts = [f"{k} {'DESC' if v == -1 else 'ASC'}" for k, v in sort.items()]
        order_by = "ORDER BY " + ", ".join(parts)

    # LIMIT
    limit_clause = f"LIMIT {limit}" if limit else ""

    return f"{select} {from_} {where} {order_by} {limit_clause};"
