# Atlas Cloud MVP

Cloud calculation service + Android management client. This is the first executable vertical slice, not the complete simulator.

## Run locally

```bash
docker compose up --build
```

API: http://localhost:8000  
Health: http://localhost:8000/health  
Interactive API: http://localhost:8000/docs

## Seed 10,000 synthetic citizens

After the service is running:

```bash
docker compose exec api python -m app.seed --count 10000
```

The seed command refuses to add records when citizens already exist unless `--append` is passed. All generated records are synthetic and carry `data_origin=synthetic`.

## Test

```bash
python -m pip install -e '.[dev]'
pytest -q
```

## First-slice scope

- PostgreSQL-backed citizen registry
- paginated/searchable citizen table API
- safe partial citizen updates
- summary metrics
- deterministic synthetic seed command
- health endpoint and CI tests

Not yet implemented: economic behavior, payroll/consumption ledgers, stock exchange, news delivery, research engine, authentication, production deployment, and Android APK. Do not expose this service publicly until authentication and TLS are added.
