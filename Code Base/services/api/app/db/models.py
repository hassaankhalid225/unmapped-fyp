"""Import every model so Alembic autogenerate sees the full metadata."""

from app.db.base import Base  # noqa: F401
from app.modules.admin.models import AuditLog  # noqa: F401
from app.modules.hazards.models import HazardAlert  # noqa: F401
from app.modules.places.models import Place, PlaceAlias, PlacePhoto  # noqa: F401
from app.modules.regions.models import Region  # noqa: F401
from app.modules.trips.models import ItineraryStop, ItineraryVersion, Trip  # noqa: F401
from app.modules.users.models import RefreshToken, User, UserPreferences  # noqa: F401
from app.modules.verification.models import CheckIn, Review, SpotCandidate  # noqa: F401
