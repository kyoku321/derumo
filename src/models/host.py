from pydantic import BaseModel

class HostInfo(BaseModel):
    hostname: str
    os_type: str
