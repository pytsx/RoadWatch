from http.client import HTTPException as UpstreamHTTPError

from fastapi import APIRouter, HTTPException, Response

from app.providers import providers

router = APIRouter(prefix="/api/providers")


@router.get("")
def list_providers():
    return [{"id": key, "name": adapter.name, "groups": adapter.groups}
            for key, adapter in providers.items()]


def adapter_for(provider: str, group: str):
    adapter = providers.get(provider)
    if adapter is None or group not in adapter.groups:
        raise HTTPException(404, "Provedor ou região desconhecida.")
    return adapter


@router.get("/{provider}/{group}/cameras")
def cameras(provider: str, group: str):
    try:
        return adapter_for(provider, group).cameras(group)
    except (OSError, ValueError, UpstreamHTTPError) as exc:
        raise HTTPException(502, "Catálogo temporariamente indisponível.") from exc


@router.get("/{provider}/{group}/cameras/{camera_id}/snapshot")
def snapshot(provider: str, group: str, camera_id: str):
    try:
        data = adapter_for(provider, group).snapshot(group, camera_id)
    except KeyError as exc:
        raise HTTPException(404, "Câmera desconhecida.") from exc
    except (OSError, ValueError, UpstreamHTTPError) as exc:
        raise HTTPException(502, "Imagem temporariamente indisponível.") from exc
    return Response(data, media_type="image/jpeg", headers={"Cache-Control": "no-store"})
