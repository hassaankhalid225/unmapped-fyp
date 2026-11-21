from __future__ import annotations

import re

from pydantic import BaseModel, EmailStr, Field, field_validator

PASSWORD_RE = re.compile(r"^(?=.*[A-Za-z])(?=.*\d).{8,128}$")


class RegisterIn(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    password: str

    @field_validator("password")
    @classmethod
    def strong_password(cls, v: str) -> str:
        if not PASSWORD_RE.match(v):
            raise ValueError("Password must be 8+ chars with at least one letter and one number")
        return v


class LoginIn(BaseModel):
    email: EmailStr
    # Upper bound stops very long inputs from making Argon2 verification a DoS vector.
    password: str = Field(min_length=1, max_length=128)


class GoogleIn(BaseModel):
    id_token: str = Field(min_length=10, max_length=4096)


class RefreshIn(BaseModel):
    refresh_token: str = Field(min_length=10, max_length=256)


class ForgotPasswordIn(BaseModel):
    email: EmailStr


class ForgotPasswordOut(BaseModel):
    status: str = "sent"
    message: str = "If that email is registered, a password reset code has been sent."
    dev_token: str | None = None  # Populated ONLY in local/test env when SMTP is not configured


class ResetPasswordIn(BaseModel):
    token: str = Field(min_length=6, max_length=128)
    new_password: str

    @field_validator("new_password")
    @classmethod
    def strong_password(cls, v: str) -> str:
        if not PASSWORD_RE.match(v):
            raise ValueError("Password must be 8+ chars with at least one letter and one number")
        return v


class TokenPair(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int
