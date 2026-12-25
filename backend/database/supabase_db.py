import logging
import re
import httpx
import json
from datetime import datetime, timezone
from typing import List, Optional, Dict, Tuple

logger = logging.getLogger('ats_resume_scorer')

from backend.core.config import SUPABASE_URL, SUPABASE_KEY

USERNAME_RE = re.compile(r'^[A-Za-z0-9_]{3,24}$')


def validate_username_format(username: str) -> Tuple[bool, str, str]:
    """Normalize and validate a username. Returns (is_valid, normalized, error_message)."""
    cleaned = (username or '').strip()
    if not cleaned:
        return False, '', 'Username is required.'
    if len(cleaned) < 3 or len(cleaned) > 24:
        return False, cleaned, 'Username must be between 3 and 24 characters.'
    if not USERNAME_RE.match(cleaned):
        return False, cleaned, 'Username may only contain letters, numbers, and underscores.'
    return True, cleaned, ''


async def is_username_available(username: str) -> Tuple[bool, str]:
    """Check case-insensitive username availability in public.profiles."""
    ok, cleaned, err = validate_username_format(username)
    if not ok:
        return False, err

    headers = _get_headers()
    if not headers:
        return False, 'Database is not configured.'

    url = f"{SUPABASE_URL.rstrip('/')}/rest/v1/profiles"
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                url,
                headers=headers,
                params={
                    'select': 'id',
                    'username': f'ilike.{cleaned}',
                    'limit': '1',
                },
            )
            response.raise_for_status()
            rows = response.json()
            if rows:
                return False, 'This username is already taken.'
            return True, ''
    except Exception as exc:
        logger.error(f"Username availability check failed: {exc}")
        return False, 'Could not verify username availability.'


async def get_user_profile(user_id: str) -> Optional[Dict]:
    """Fetch the profile row for the authenticated user_id."""
    headers = _get_headers()
    if not headers:
        return None

    url = f"{SUPABASE_URL.rstrip('/')}/rest/v1/profiles"
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                url,
                headers=headers,
                params={
                    'select': 'id,username,created_at,updated_at',
                    'id': f'eq.{user_id}',
                    'limit': '1',
                },
            )
            response.raise_for_status()
            rows = response.json()
            return rows[0] if rows else None
    except Exception as exc:
        logger.error(f"Failed to fetch profile for {user_id}: {exc}")
        return None


async def upsert_user_profile(user_id: str, username: str) -> Tuple[Optional[Dict], Optional[str]]:
    """Create or update the user's profile with case-insensitive uniqueness check."""
    ok, cleaned, err = validate_username_format(username)
    if not ok:
        return None, err

    headers = _get_headers()
    if not headers:
        return None, 'Database is not configured.'

    url = f"{SUPABASE_URL.rstrip('/')}/rest/v1/profiles"
    try:
        async with httpx.AsyncClient() as client:
            # Check if another user already owns this username (case-insensitive)
            check_resp = await client.get(
                url,
                headers=headers,
                params={
                    'select': 'id',
                    'username': f'ilike.{cleaned}',
                    'id': f'neq.{user_id}',
                    'limit': '1',
                },
            )
            check_resp.raise_for_status()
            if check_resp.json():
                return None, 'This username is already taken.'

            upsert_headers = {
                **headers,
                'Prefer': 'resolution=merge-duplicates,return=representation',
            }
            payload = {
                'id': user_id,
                'username': cleaned,
                'updated_at': datetime.now(timezone.utc).isoformat(),
            }
            resp = await client.post(url, headers=upsert_headers, json=payload)
            if resp.status_code == 409:
                return None, 'This username is already taken.'
            resp.raise_for_status()
            rows = resp.json()
            return (rows[0] if rows else payload), None
    except httpx.HTTPStatusError as exc:
        if exc.response is not None and exc.response.status_code == 409:
            return None, 'This username is already taken.'
        logger.error(f"Failed to upsert profile for {user_id}: {exc}")
        return None, 'Could not save profile.'
    except Exception as exc:
        logger.error(f"Failed to upsert profile for {user_id}: {exc}")
        return None, 'Could not save profile.'

def _get_headers():
    if not SUPABASE_URL or not SUPABASE_KEY:
        return None
    return {
        "apikey": SUPABASE_KEY,
        "Authorization": f"Bearer {SUPABASE_KEY}",
        "Content-Type": "application/json",
        "Prefer": "return=representation"
    }

async def save_analysis(user_id: str, filename: str, analysis_result: Dict) -> Optional[str]:
    headers = _get_headers()
    if not headers:
        return None

    def _json_default(o):
        if hasattr(o, 'model_dump'):
            return o.model_dump()
        return str(o)
    serializable_result = json.loads(json.dumps(analysis_result, default=_json_default))

    doc = {
        "user_id": user_id,
        "filename": filename,
        "ats_score": serializable_result.get("ats_score", 0),
        "keyword_match": serializable_result.get("keyword_match", 0),
        "missing_keywords": serializable_result.get("missing_keywords", []),
        "created_at": datetime.now(timezone.utc).isoformat(),
        "analysis_result": serializable_result,
    }

    url = f"{SUPABASE_URL.rstrip('/')}/rest/v1/analyses"
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(url, headers=headers, json=doc)
            response.raise_for_status()
            data = response.json()
            if data and len(data) > 0:
                inserted_id = str(data[0].get("id"))
                logger.info(f"Saved analysis for user {user_id}: {inserted_id}")
                return inserted_id
            return None
    except Exception as exc:
        logger.error(f"Failed to save analysis to Supabase: {exc}")
        return None


async def get_user_history(user_id: str) -> List[Dict]:
    headers = _get_headers()

    if not headers:
        logger.error("Supabase headers are missing.")
        return []

    url = f"{SUPABASE_URL.rstrip('/')}/rest/v1/analyses"

    try:
        timeout = httpx.Timeout(10.0, connect=5.0)

        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.get(
                url,
                headers=headers,
                params={
                    "user_id": f"eq.{user_id}",
                    "select": (
                        "id,filename,ats_score,keyword_match,"
                        "missing_keywords,created_at,analysis_result"
                    ),
                    "order": "created_at.desc",
                    "limit": "100",
                },
            )

            response.raise_for_status()
            docs = response.json()

        return [
            {
                "id": str(doc.get("id")),
                "filename": doc.get("filename", "resume"),
                "resume_name": doc.get("filename", "resume"),
                "job_title": "Software Engineer",
                "ats_score": doc.get("ats_score", 0),
                "keyword_match": doc.get("keyword_match", 0),
                "missing_keywords": doc.get("missing_keywords", []),
                "date": doc.get("created_at", ""),
                "created_at": doc.get("created_at", ""),
                "analysis_result": doc.get("analysis_result", {}),
            }
            for doc in docs
        ]

    except httpx.TimeoutException:
        logger.error("Supabase history request timed out.")
        return []

    except httpx.HTTPStatusError as exc:
        logger.error(
            "Supabase history HTTP error: %s - %s",
            exc.response.status_code,
            exc.response.text[:500],
        )
        return []

    except Exception:
        logger.exception("Unexpected error fetching Supabase history.")
        return []

async def delete_analysis(analysis_id: str, user_id: str) -> bool:
    headers = _get_headers()
    if not headers:
        return False

    url = f"{SUPABASE_URL.rstrip('/')}/rest/v1/analyses"
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.delete(
                url, 
                headers=headers, 
                params={
                    "id": f"eq.{analysis_id}",
                    "user_id": f"eq.{user_id}"
                }
            )
            response.raise_for_status()
            return True
    except Exception as exc:
        logger.error(f"Failed to delete analysis {analysis_id}: {exc}")
        return False
