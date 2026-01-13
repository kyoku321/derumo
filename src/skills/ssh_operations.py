from typing import Dict
from src.models.host import HostInfo

class SSHManager:
    """Manages host configurations for advisory mode (no actual SSH connections)"""
    def __init__(self, hosts_config: Dict[str, dict]):
        self.hosts = hosts_config
    
    def get_host_info(self, hostname: str) -> HostInfo:
        """Get host information from config"""
        if hostname not in self.hosts:
            raise ValueError(f"Host '{hostname}' not found in configuration")
        return HostInfo(**self.hosts[hostname])
