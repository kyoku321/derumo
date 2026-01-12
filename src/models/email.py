from pydantic import BaseModel
from typing import List

class EmailParseResult(BaseModel):
    system_name: str
    vulnerability_id: str
    title: str
    risk_level: int
    cve_id: str
    target_hosts: List[str]
    package_name: str
    deadline: str
    cvss_score: str
