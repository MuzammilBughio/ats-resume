from typing import Any, Dict, List
from frontend.services.local_backend import request, ensure_models_loaded

def _headers(token):
    return {"Authorization": f"Bearer {token}"}


def _json(method, path, **kwargs):
    response = request(method, f"/api/v1{path}", **kwargs)
    response.raise_for_status()
    return response.json()


def health_check():
    return _json("GET", "/health")


def analyze_resume(
    resume_file, access_token: str, job_description: str = ""
) -> Dict[str, Any]:

    # Load AI models only when resume analysis is requested.
    ensure_models_loaded()

    return _json(
        "POST",
        "/analyze-resume",
        headers=_headers(access_token),
        files={
            "resume": (
                resume_file.name,
                resume_file.getvalue(),
                resume_file.type,
            )
        },
        data={"job_description": job_description},
    )


def get_history(access_token: str) -> List[Dict[str, Any]]:
    return _json("GET", "/history", headers=_headers(access_token))


def delete_history_entry(analysis_id: str, access_token: str):
    _json("DELETE", f"/history/{analysis_id}",
          headers=_headers(access_token))


def generate_pdf(analysis_data: Dict[str, Any], access_token: str) -> bytes:
    response = request(
        "POST", "/api/v1/generate-pdf",
        json=analysis_data, headers=_headers(access_token),
    )
    response.raise_for_status()
    return response.content


def get_history_pdf(analysis_id: str, access_token: str) -> bytes:
    response = request(
        "GET", f"/api/v1/history/{analysis_id}/pdf",
        headers=_headers(access_token),
    )
    response.raise_for_status()
    return response.content


def check_username_available(username: str):
    return _json("GET", "/auth/username-available",
                 params={"username": username})


def get_profile(access_token: str):
    response = request(
        "GET", "/api/v1/profile", headers=_headers(access_token)
    )
    if response.status_code == 404:
        return None
    response.raise_for_status()
    return response.json()


def save_profile(access_token: str, username: str):
    return _json("POST", "/profile", headers=_headers(access_token),
                 json={"username": username})