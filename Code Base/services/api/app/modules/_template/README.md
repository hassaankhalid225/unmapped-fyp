# Module template

Copy this folder to create a new module: `cp -r _template <name>`.

| File | Responsibility | May import |
|---|---|---|
| `models.py` | SQLAlchemy tables | `app.db`, `app.core.enums` |
| `schemas.py` | Pydantic request/response DTOs | `app.core.enums` |
| `repository.py` | DB queries only, no business rules | models |
| `service.py` | Business logic, orchestration, raises `AppError`s | repository, other modules' **services** |
| `router.py` | HTTP only: parse, call service, return schema | service, `app.api.deps` |

Register the router in `app/api/router.py`.
