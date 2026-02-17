import uuid
from fastapi import APIRouter
from pydantic import BaseModel

from app.infrastructure.minio_client import presign_put
from app.infrastructure.security import CurrentUser


router = APIRouter()


class PresignReq(BaseModel):
    session_id: uuid.UUID


@router.post("/presign")
def presign_upload(req: PresignReq, user: CurrentUser) -> dict:
    object_name = f"{req.session_id}.webm"
    url = presign_put(object_name)
    return {"url": url, "object": object_name, "bucket": "records", "method": "PUT"}
