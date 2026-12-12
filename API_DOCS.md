# Network Route Optimizer APIs

base url - http://127.0.0.1:8000
run - `uvicorn asgi:app --reload` (swagger is at /docs)

No auth needed. Edges are directed, so A->B and B->A are 2 different edges.
All errors come like `{"detail": "..."}`


## Nodes

### Add node  (POST /nodes)

```
curl -X POST 'http://127.0.0.1:8000/nodes' \
-H 'Content-Type: application/json' \
-d '{"name": "ServerA"}'
```

201
```
{
    "id": 1,
    "name": "ServerA"
}
```

400 - name is missing/blank -> "Node name is required"
400 - name already there -> "Node 'ServerA' already exists"


### List nodes  (GET /nodes)

```
curl 'http://127.0.0.1:8000/nodes?page=2&page_size=2'
```

page (default 1) and page_size (default 50, max 100) are optional.

200
```
{
    "nodes": [
        {"id": 3, "name": "ServerC"},
        {"id": 4, "name": "ServerD"}
    ],
    "page": 2,
    "page_size": 2,
    "count": 2,
    "next": null,
    "previous": "/nodes?page=1&page_size=2"
}
```

count is how many nodes came in this page. next is null on the last page, previous is null on the first page.
If the page is past the end you just get an empty nodes list.

400 - page < 1, page_size < 1 or page_size > 100


### Delete node  (DELETE /nodes/{id})

```
curl -X DELETE 'http://127.0.0.1:8000/nodes/3'
```

200
```
{"message": "Node 3 deleted"}
```

404 - "Node 999 not found"
400 - node still has edges -> "Node 1 has 2 edge(s), delete them first"


## Edges

### Add edge  (POST /edges)

```
curl -X POST 'http://127.0.0.1:8000/edges' \
-H 'Content-Type: application/json' \
-d '{"source": "ServerA", "destination": "ServerB", "latency": 12.5}'
```

201
```
{
    "id": 1,
    "source": "ServerA",
    "destination": "ServerB",
    "latency": 12.5
}
```

All of these are 400
- "Source is required"
- "Destination is required"
- "Latency is required"
- "Latency must be greater than 0"
- "Source and destination must be different"
- "Node 'Nope' not found"  (source or destination node does not exist)
- "Edge ServerA -> ServerB already exists"

If latency is not a number (like "abc") you will get a 422 from fastapi.


### List edges  (GET /edges)

Same as list nodes, same page and page_size params and same errors. Only the key is `edges`.

```
curl 'http://127.0.0.1:8000/edges?page=1&page_size=2'
```

200
```
{
    "edges": [
        {"id": 1, "source": "ServerA", "destination": "ServerB", "latency": 12.5},
        {"id": 2, "source": "ServerB", "destination": "ServerD", "latency": 10.9}
    ],
    "page": 1,
    "page_size": 2,
    "count": 2,
    "next": "/edges?page=2&page_size=2",
    "previous": null
}
```


### Delete edge  (DELETE /edges/{id})

```
curl -X DELETE 'http://127.0.0.1:8000/edges/3'
```

200 -> `{"message": "Edge 3 deleted"}`
404 -> "Edge 999 not found"


## Routes

### Shortest route  (POST /routes/shortest)

Gives the path with the lowest total latency, it follows the edge direction.
Every successful call gets saved in history.

```
curl -X POST 'http://127.0.0.1:8000/routes/shortest' \
-H 'Content-Type: application/json' \
-d '{"source": "ServerA", "destination": "ServerD"}'
```

200
```
{
    "total_latency": 23.4,
    "path": ["ServerA", "ServerB", "ServerD"]
}
```

404 - no path -> "No path exists between ServerD and ServerA"

400
- "Source is required" / "Destination is required"
- "Source and destination must be different"
- "Node 'Nope' not found"


### History  (GET /routes/history)

Old shortest route calls, latest first.

```
curl 'http://127.0.0.1:8000/routes/history?source=ServerA&limit=10&date_from=2026-02-20&date_to=2026-02-21'
```

All params are optional
- source, destination - exact node name
- limit - 1 to 100, default 50
- date_from, date_to - only YYYY-MM-DD. date_to day is also included

200
```
[
    {
        "id": 2,
        "source": "ServerA",
        "destination": "ServerB",
        "total_latency": 12.5,
        "path": ["ServerA", "ServerB"],
        "created_at": "2026-12-12T20:23:35Z"
    },
    {
        "id": 1,
        "source": "ServerA",
        "destination": "ServerD",
        "total_latency": 23.4,
        "path": ["ServerA", "ServerB", "ServerD"],
        "created_at": "2026-12-12T20:23:35Z"
    }
]
```

created_at is UTC. Nothing found -> `[]`

400
- "limit must be greater than 0"
- "limit must be 100 or less"
- "Invalid date_from, use YYYY-MM-DD" (same for date_to)
- "date_from must not be after date_to"


## Health

`curl http://127.0.0.1:8000/health` -> `{"status": "ok"}`
