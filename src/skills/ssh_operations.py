import paramiko
from typing import Dict
from src.config import Config
from src.models.host import HostInfo

class SSHManager:
    def __init__(self, hosts_config: Dict[str, dict]):
        self.hosts = hosts_config
        self.username = Config.SSH_USERNAME
        self.password = Config.SSH_PASSWORD
    
    def get_host_info(self, hostname: str) -> HostInfo:
        return HostInfo(**self.hosts[hostname])
    
    def execute_command(self, hostname: str, command: str) -> str:
        host = self.get_host_info(hostname)
        
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        
        try:
            client.connect(
                hostname=host.hostname,
                port=22,
                username=self.username,
                password=self.password,
                timeout=30
            )
            
            stdin, stdout, stderr = client.exec_command(command, timeout=120)
            output = stdout.read().decode('utf-8', errors='ignore')
            error = stderr.read().decode('utf-8', errors='ignore')
            
            if error:
                return f"ERROR: {error}"
            
            return output.strip()
        finally:
            client.close()
    
    def check_package_version(self, hostname: str, package_name: str) -> str:
        host = self.get_host_info(hostname)
        os_type = host.os_type
        
        if os_type in ["ubuntu", "debian"]:
            command = f"dpkg -l | grep {package_name} || apt-cache policy {package_name}"
        elif os_type in ["centos", "rhel", "amzn"]:
            command = f"rpm -q {package_name} || yum info {package_name}"
        else:
            return f"Unsupported OS type: {os_type}"
        
        return self.execute_command(hostname, command)
    
    def apply_patch(self, hostname: str, package_name: str) -> str:
        host = self.get_host_info(hostname)
        os_type = host.os_type
        
        if os_type in ["ubuntu", "debian"]:
            command = f"sudo DEBIAN_FRONTEND=noninteractive apt-get update && sudo DEBIAN_FRONTEND=noninteractive apt-get install -y {package_name}"
        elif os_type in ["centos", "rhel", "amzn"]:
            command = f"sudo yum update -y {package_name}"
        else:
            return f"Unsupported OS type: {os_type}"
        
        return self.execute_command(hostname, command)
    
    def verify_patch(self, hostname: str, package_name: str) -> str:
        return self.check_package_version(hostname, package_name)
