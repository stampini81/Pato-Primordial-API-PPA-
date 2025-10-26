import os
from fastapi import HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

TOKENS = {t.strip() for t in os.getenv("API_TOKENS","").split(",") if t.strip()}
bearer = HTTPBearer(auto_error=False)

def require_token(creds: HTTPAuthorizationCredentials = Depends(bearer)):
    if not TOKENS:
        return  # sem auth em dev
    if not creds or creds.scheme.lower() != "bearer" or creds.credentials not in TOKENS:
        raise HTTPException(401, "Token inválido")
