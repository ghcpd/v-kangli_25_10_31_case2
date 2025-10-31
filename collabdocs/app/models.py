from pydantic import BaseModel


class UpdateMessage(BaseModel):
    type: str
    content: str


class InitMessage(BaseModel):
    type: str = "init"
    content: str
    version: int
    user_count: int


class DocUpdateMessage(BaseModel):
    type: str = "doc_update"
    content: str
    version: int
    user_count: int


class PresenceMessage(BaseModel):
    type: str = "presence"
    user_count: int


class ErrorMessage(BaseModel):
    type: str = "error"
    message: str
