"""
Optional Clerk session verification.

Off by default (REQUIRE_AUTH=false in .env) so you can test the backend
immediately without wiring credentials. Flip it on once you're ready to
protect the chat endpoint.

To turn it on:
  1. In the Clerk Dashboard -> your app -> "API keys" / "Show JWKS URL",
     copy the JWKS URL (looks like
     https://<your-domain>.clerk.accounts.dev/.well-known/jwks.json)
  2. Set CLERK_JWKS_URL to that value, and CLERK_ISSUER to the same URL
     without the "/.well-known/jwks.json" suffix.
  3. Set REQUIRE_AUTH=true.

This verifies the JWT signature and expiry against Clerk's public keys.
PyJWKClient caches the JWKS response internally, so this doesn't hit
Clerk on every request.
"""

from functools import lru_cache

import jwt
from fastapi import Header, HTTPException

from .config import get_settings


@lru_cache
def _jwk_client(jwks_url: str) -> jwt.PyJWKClient:
    return jwt.PyJWKClient(jwks_url, cache_keys=True, lifespan=3600)


async def get_current_user(authorization: str | None = Header(default=None)) -> dict | None:
    """
    FastAPI dependency. Returns the decoded token claims if REQUIRE_AUTH
    is true and the token is valid; returns None if auth is disabled;
    raises 401 if auth is required and the token is missing/invalid.
    """
    settings = get_settings()

    if not settings.require_auth:
        return None

    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing bearer token")

    token = authorization.removeprefix("Bearer ").strip()

    if not settings.clerk_jwks_url:
        raise HTTPException(status_code=500, detail="CLERK_JWKS_URL is not configured")

    try:
        signing_key = _jwk_client(settings.clerk_jwks_url).get_signing_key_from_jwt(token)
        claims = jwt.decode(
            token,
            signing_key.key,
            algorithms=["RS256"],
            issuer=settings.clerk_issuer or None,
            options={"verify_aud": False},
        )
    except Exception as exc:  # noqa: BLE001 - surface as a clean 401
        raise HTTPException(status_code=401, detail=f"Invalid session token: {exc}") from exc

    return claims


async def get_optional_claims(authorization: str | None = Header(default=None)) -> dict | None:
    """
    Best-effort version of get_current_user: never raises. If a valid
    bearer token is present, returns its claims (so we know *who* to
    save a conversation under); if there's no token, or it fails to
    verify, just returns None instead of blocking the request.

    This is what lets guests keep chatting (unsaved) while signed-in
    users get their history persisted — without REQUIRE_AUTH gating
    the whole endpoint.

    Needs CLERK_JWKS_URL / CLERK_ISSUER set in .env even though
    REQUIRE_AUTH can stay false — those are what make verification
    possible at all.
    """
    settings = get_settings()

    if not authorization or not authorization.startswith("Bearer "):
        return None
    if not settings.clerk_jwks_url:
        return None

    token = authorization.removeprefix("Bearer ").strip()
    try:
        signing_key = _jwk_client(settings.clerk_jwks_url).get_signing_key_from_jwt(token)
        return jwt.decode(
            token,
            signing_key.key,
            algorithms=["RS256"],
            issuer=settings.clerk_issuer or None,
            options={"verify_aud": False},
        )
    except Exception:  # noqa: BLE001 - treat any failure as "not signed in"
        return None
