"""Supabase (free-tier PostgreSQL) storage for appliance profiles and bill history.

No personal information is stored: a profile is just a user-chosen code + appliances + bill history + rate.
Needs SUPABASE_URL and SUPABASE_KEY in Streamlit secrets and the `profiles` table (see supabase_schema.sql).
If not configured, the app keeps working with session data only.
"""
from datetime import datetime, timezone

import streamlit as st

TABLE = "profiles"


def _why(e) -> str:
    """Short, key-free description of an error, e.g. 'ClientError 403: API key not valid'."""
    code = next((str(getattr(e, a)) for a in ("code", "status_code", "status") if getattr(e, a, None)), "")
    msg = str(getattr(e, "message", "") or e).replace("\n", " ")
    return f"{type(e).__name__} {code}: {msg[:160]}".replace("  ", " ")


def _secret(key, default=""):
    try:
        return st.secrets.get(key, default)
    except Exception:
        return default


def is_enabled() -> bool:
    url, key = _secret("SUPABASE_URL"), _secret("SUPABASE_KEY")
    if not url or not key or str(url).startswith("YOUR_") or str(key).startswith("YOUR_"):
        return False
    try:
        import supabase  # noqa: F401
        return True
    except ImportError:
        return False


@st.cache_resource
def _client():
    from supabase import create_client
    return create_client(_secret("SUPABASE_URL"), _secret("SUPABASE_KEY"))


def save_profile(code: str, appliances: list, history: list, rate: float):
    code = code.strip().lower()
    if not code:
        return False, "Enter a profile code first."
    try:
        _client().table(TABLE).upsert({
            "code": code, "appliances": appliances, "history": history, "rate": float(rate),
            "updated_at": datetime.now(timezone.utc).isoformat(),
        }).execute()
        return True, f"Saved profile '{code}'."
    except Exception as e:
        return False, f"Could not save: {_why(e)}"


def load_profile(code: str):
    """Returns (data_or_None, message)."""
    code = code.strip().lower()
    if not code:
        return None, "Enter a profile code first."
    try:
        res = _client().table(TABLE).select("*").eq("code", code).execute()
        if not res.data:
            return None, f"No profile named '{code}'."
        return res.data[0], f"Loaded profile '{code}'."
    except Exception as e:
        return None, f"Could not load: {_why(e)}"