# Run from "Code Base/". On Windows use Git Bash or WSL (or run the commands manually).
API=services/api
MOBILE=apps/mobile
ADMIN=apps/admin

.PHONY: up down logs api-dev api-test api-lint api-migrate api-migration api-seed mobile-get mobile-test mobile-analyze admin-dev admin-build ml-test ml-discover osrm-prepare test

up:            ; docker compose up -d db redis api
down:          ; docker compose down
logs:          ; docker compose logs -f api

api-dev:       ; cd $(API) && uvicorn app.main:app --reload
api-test:      ; cd $(API) && pytest -q
api-lint:      ; cd $(API) && ruff check . && ruff format --check . && mypy app/planner
api-migrate:   ; cd $(API) && alembic upgrade head
api-migration: ; cd $(API) && alembic revision --autogenerate -m "$(m)"
api-seed:      ; cd $(API) && python -m scripts.seed

mobile-get:    ; cd $(MOBILE) && flutter pub get
mobile-test:   ; cd $(MOBILE) && flutter test
mobile-analyze:; cd $(MOBILE) && flutter analyze

admin-dev:     ; cd $(ADMIN) && npm run dev
admin-build:   ; cd $(ADMIN) && npm run typecheck && npm run build

ml-test:       ; cd ml && pytest -q
ml-discover:   ; cd ml && unmapped-ml discover --posts data/samples/posts_sample.jsonl --gazetteer data/gazetteer_seed.csv --out data/processed/candidates.jsonl

osrm-prepare:  ; ./infra/osrm/prepare.sh

test: api-test ml-test admin-build mobile-test
