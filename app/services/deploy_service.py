import base64

import httpx

from app.config import settings
from app.exceptions import BuilderError


def commit_file_to_github(
    repo_relative_path: str,
    html_content: str,
    commit_message: str,
) -> tuple[str, str]:
    """
    Actualiza directamente un archivo HTML en el repositorio GitHub real (ej. Eui18/landing-Vio).
    Si faltan credenciales GITHUB_TOKEN o GITHUB_REPO, lanza 424 sin simular éxito.
    """
    if not settings.GITHUB_TOKEN or not settings.GITHUB_REPO:
        raise BuilderError(
            "Publicación externa pendiente: configura GITHUB_TOKEN y GITHUB_REPO "
            "en Builder API para subir los cambios al repositorio real.",
            status_code=424,
        )

    owner_repo = settings.GITHUB_REPO
    branch = settings.GITHUB_BRANCH
    api_url = f"https://api.github.com/repos/{owner_repo}/contents/{repo_relative_path}"
    headers = {
        "Authorization": f"Bearer {settings.GITHUB_TOKEN}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }

    encoded = base64.b64encode(html_content.encode("utf-8")).decode("ascii")

    try:
        with httpx.Client(timeout=15.0) as client:
            existing_sha = None
            get_res = client.get(api_url, params={"ref": branch}, headers=headers)
            if get_res.status_code == 200:
                existing_sha = get_res.json().get("sha")
            elif get_res.status_code != 404:
                raise BuilderError(
                    "No se pudo consultar el archivo actual en GitHub.",
                    status_code=502,
                )

            payload: dict[str, str] = {
                "message": commit_message,
                "content": encoded,
                "branch": branch,
            }
            if existing_sha:
                payload["sha"] = existing_sha

            put_res = client.put(api_url, json=payload, headers=headers)
            if put_res.status_code not in (200, 201):
                raise BuilderError(
                    "GitHub rechazó la actualización del archivo.",
                    status_code=502,
                )
    except httpx.RequestError as exc:
        raise BuilderError(
            "No se pudo conectar con GitHub para publicar los cambios.",
            status_code=502,
        ) from exc

    owner, repo = owner_repo.split("/", 1)
    public_url = (
        f"https://{owner}.github.io/{repo}/"
        if repo_relative_path == "index.html"
        else f"https://{owner}.github.io/{repo}/{repo_relative_path}"
    )
    return public_url, f"Publicado en {owner_repo} ({branch})"
