import unittest
from unittest.mock import Mock, patch
from src.skills.ssh_operations import SSHManager

class TestSSHOperations(unittest.TestCase):
    def setUp(self):
        hosts_config = {
            "test-server": {
                "hostname": "test.example.com",
                "os_type": "ubuntu"
            }
        }
        self.ssh_manager = SSHManager(hosts_config)
    
    @patch('src.skills.ssh_operations.paramiko.SSHClient')
    def test_check_package_version_ubuntu(self, mock_ssh):
        mock_client = Mock()
        mock_ssh.return_value = mock_client
        mock_stdout = Mock()
        mock_stdout.read.return_value = b"libcaca  0.99.beta19-2.2  amd64"
        mock_stderr = Mock()
        mock_stderr.read.return_value = b""
        mock_client.exec_command.return_value = (None, mock_stdout, mock_stderr)
        
        result = self.ssh_manager.check_package_version("test-server", "libcaca")
        
        self.assertIn("libcaca", result)
    
    def test_get_host_info(self):
        host_info = self.ssh_manager.get_host_info("test-server")
        self.assertEqual(host_info.hostname, "test.example.com")
        self.assertEqual(host_info.os_type, "ubuntu")

if __name__ == '__main__':
    unittest.main()
