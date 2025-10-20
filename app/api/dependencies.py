from fastapi import Header, HTTPException, status, Depends, Request



async def get_services(request: Request):
    return request.app.state.service


async def get_store(request: Request):
    return request.app.state.store


async def verify_api_key(request: Request, x_api_key: str | None = Header(default=None)):
    if hasattr(request.app.state, "settings"):
        configured_key = getattr(request.app.state.settings, "API_KEY", None)
    else:
        raise ValueError("API KEY NOT FOUND")

    if x_api_key is None or x_api_key != configured_key:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid API key")
    return True