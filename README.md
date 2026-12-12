# network-route-optimizer-api

## Tech stack

- Python 3.12
- FastAPI
- Uvicorn
- SQLite

## Log folder setup (do this once before starting the server)

Logs are written to `/var/log/network-route-optimizer`. The folder has to exist and be owned by your user, otherwise the server will not start (PermissionError).

```
sudo mkdir -p /var/log/network-route-optimizer
sudo chown $USER:$USER /var/log/network-route-optimizer
example - sudo chown akshay:akshay /var/log/network-route-optimizer

ls -ld /var/log/network-route-optimizer
```
Watch the logs with `tail -f /var/log/network-route-optimizer/app.log`
