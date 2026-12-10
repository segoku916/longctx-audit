SESSIONS = {}
def current_user(req):
    return SESSIONS.get(req.headers.get("X-Session"))
