from __future__ import annotations

from fastapi import APIRouter, Request, status

from app.api.deps import SessionDep
from app.core.config import settings
from app.core.rate_limit import limiter
from app.modules.auth.schemas import (
    ForgotPasswordIn,
    ForgotPasswordOut,
    GoogleIn,
    LoginIn,
    RefreshIn,
    RegisterIn,
    ResetPasswordIn,
    TokenPair,
)
from app.modules.auth.service import AuthService
from app.modules.users.repository import UserRepository

router = APIRouter(prefix="/auth", tags=["auth"])


def _svc(session) -> AuthService:
    return AuthService(UserRepository(session))


@router.post("/register", response_model=TokenPair, status_code=status.HTTP_201_CREATED)
@limiter.limit(settings.rate_limit_auth)
async def register(request: Request, data: RegisterIn, session: SessionDep) -> TokenPair:
    return await _svc(session).register(data, request.headers.get("user-agent"))


@router.post("/login", response_model=TokenPair)
@limiter.limit(settings.rate_limit_auth)
async def login(request: Request, data: LoginIn, session: SessionDep) -> TokenPair:
    return await _svc(session).login(data, request.headers.get("user-agent"))


@router.post("/google", response_model=TokenPair)
@limiter.limit(settings.rate_limit_auth)
async def google(request: Request, data: GoogleIn, session: SessionDep) -> TokenPair:
    return await _svc(session).google(data.id_token, request.headers.get("user-agent"))


@router.post("/refresh", response_model=TokenPair)
@limiter.limit(settings.rate_limit_auth)
async def refresh(request: Request, data: RefreshIn, session: SessionDep) -> TokenPair:
    return await _svc(session).refresh(data.refresh_token, request.headers.get("user-agent"))


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
@limiter.limit(settings.rate_limit_auth)
async def logout(request: Request, data: RefreshIn, session: SessionDep) -> None:
    await _svc(session).logout(data.refresh_token)


@router.post("/forgot-password", response_model=ForgotPasswordOut)
@limiter.limit(settings.rate_limit_auth)
async def forgot_password(request: Request, data: ForgotPasswordIn, session: SessionDep) -> ForgotPasswordOut:
    return await _svc(session).forgot_password(data.email)


@router.post("/reset-password", status_code=status.HTTP_204_NO_CONTENT)
@limiter.limit(settings.rate_limit_auth)
async def reset_password(request: Request, data: ResetPasswordIn, session: SessionDep) -> None:
    await _svc(session).reset_password(data.token, data.new_password)
