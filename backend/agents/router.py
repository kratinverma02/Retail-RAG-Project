def route_query(query):
    query = query.lower()

    if "analyze" in query or "insight" in query:
        return "insight"

    elif "compare" in query:
        return "compare"

    elif "sales" in query or "revenue" in query:
        return "sales"

    else:
        return "qa"
