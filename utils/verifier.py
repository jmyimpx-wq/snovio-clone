import re, socket, dns.resolver

DISPOSABLE_DOMAINS = {
    "mailinator.com","10minutemail.com","guerrillamail.com","yopmail.com","tempmail.io","trashmail.com"
}
ROLE_PREFIXES = {"admin","info","sales","support","contact","help","office","hello","team"}

EMAIL_RE = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"

def regex_ok(email: str) -> bool:
    if not isinstance(email, str): return False
    return re.match(EMAIL_RE, email.strip()) is not None

def domain_ok(domain: str) -> bool:
    try:
        socket.gethostbyname(domain)
        return True
    except Exception:
        return False

def mx_ok(domain: str) -> bool:
    try:
        answers = dns.resolver.resolve(domain, "MX")
        return len(answers) > 0
    except Exception:
        return False

def is_disposable(domain: str) -> bool:
    return domain.lower() in DISPOSABLE_DOMAINS

def is_role(email: str) -> bool:
    local = (email or "").split("@")[0].lower()
    first_token = local.split(".")[0].split("+")[0]
    return first_token in ROLE_PREFIXES

def check(email: str):
    email = str(email or "").strip()
    r = regex_ok(email)
    if not r:
        return {"regex": False, "domain": False, "mx": False, "role": False, "disposable": False, "status": "Invalid"}
    domain = email.split("@")[-1]
    d = domain_ok(domain)
    m = mx_ok(domain) if d else False
    role = is_role(email)
    disp = is_disposable(domain)
    # Scoring
    if r and d and m and not disp and not role:
        status = "Valid"
    elif r and (d or m):
        status = "Doubtful"
    else:
        status = "Invalid"
    return {"regex": r, "domain": d, "mx": m, "role": role, "disposable": disp, "status": status}
