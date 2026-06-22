from fastapi import Request, HTTPException


def require_auth(request: Request):
    user_id = getattr(request.state, "user_id", None)
    if not user_id:
        raise HTTPException(status_code=302, headers={"Location": "/auth/login"})
    return user_id
