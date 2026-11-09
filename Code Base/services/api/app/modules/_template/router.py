from fastapi import APIRouter

router = APIRouter(prefix="/example", tags=["example"])


@router.get("")
async def list_examples() -> list[dict]:
    return []
