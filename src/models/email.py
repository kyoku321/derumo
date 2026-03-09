from pydantic import BaseModel
from typing import List

class VulnerabilityInfo(BaseModel):
    """Individual vulnerability information"""
    vulnerability_id: str
    title: str
    risk_level: int
    cve_id: str
    target_hosts: List[str]
    package_name: str
    deadline: str
    cvss_score: str

class EmailParseResult(BaseModel):
    """Email containing one or more vulnerabilities"""
    system_name: str
    vulnerabilities: List[VulnerabilityInfo]
    
    @property
    def max_risk_level(self) -> int:
        """Highest risk level across all vulnerabilities"""
        return max(v.risk_level for v in self.vulnerabilities) if self.vulnerabilities else 0
