import json
from typing import List, Callable
from src.llm.client import LLMClient
from src.llm.command_prompts import COMMAND_DECISION_PROMPT
from src.skills.ssh_operations import SSHManager
from src.state.state_manager import ExecutionStep, ExecutionState

class AgentExecutor:
    """Orchestrates interactive step-by-step patch execution"""
    
    def __init__(self, llm_client: LLMClient, ssh_manager: SSHManager):
        self.llm = llm_client
        self.ssh = ssh_manager
    
    def plan_execution(self, hostname: str, package_name: str, task_description: str = "セキュリティパッチ適用") -> List[ExecutionStep]:
        """
        Use vLLM to generate execution plan for patching
        
        Args:
            hostname: Target host
            package_name: Package to patch
            task_description: Description of the task
            
        Returns:
            List of ExecutionStep objects
        """
        host_info = self.ssh.get_host_info(hostname)
        os_type = host_info.os_type
        
        # Format prompt
        prompt = COMMAND_DECISION_PROMPT.format(
            task_description=task_description,
            hostname=hostname,
            os_type=os_type,
            package_name=package_name
        )
        
        messages = [
            {"role": "system", "content": "あなたはLinuxシステム管理者です。"},
            {"role": "user", "content": prompt}
        ]
        
        try:
            response = self.llm.chat_completion(
                messages=messages,
                temperature=0.0,
                enable_thinking=False
            )
            
            # Extract JSON from response
            json_str = self._extract_json(response)
            data = json.loads(json_str)
            
            # Convert to ExecutionStep objects
            steps = []
            for step_data in data.get("steps", []):
                steps.append(ExecutionStep(
                    step_number=step_data.get("step_number", len(steps) + 1),
                    action=step_data.get("action", "unknown"),
                    command=step_data.get("command", ""),
                    description=step_data.get("description", "")
                ))
            
            return steps
            
        except Exception as e:
            print(f"❌ LLM command planning failed: {e}")
            # Fallback to default plan
            return self._get_default_plan(hostname, package_name, os_type)
    
    def _get_default_plan(self, hostname: str, package_name: str, os_type: str) -> List[ExecutionStep]:
        """Fallback execution plan if LLM fails"""
        if os_type in ["ubuntu", "debian"]:
            return [
                ExecutionStep(
                    step_number=1,
                    action="check_version",
                    command=f"dpkg -l | grep {package_name}",
                    description="現在のバージョンを確認"
                ),
                ExecutionStep(
                    step_number=2,
                    action="update_package",
                    command=f"sudo DEBIAN_FRONTEND=noninteractive apt-get update && sudo DEBIAN_FRONTEND=noninteractive apt-get install -y {package_name}",
                    description="パッケージを更新"
                ),
                ExecutionStep(
                    step_number=3,
                    action="verify_update",
                    command=f"dpkg -l | grep {package_name}",
                    description="更新後のバージョンを確認"
                )
            ]
        elif os_type in ["centos", "rhel", "amzn"]:
            return [
                ExecutionStep(
                    step_number=1,
                    action="check_version",
                    command=f"rpm -q {package_name}",
                    description="現在のバージョンを確認"
                ),
                ExecutionStep(
                    step_number=2,
                    action="update_package",
                    command=f"sudo yum update -y {package_name}",
                    description="パッケージを更新"
                ),
                ExecutionStep(
                    step_number=3,
                    action="verify_update",
                    command=f"rpm -q {package_name}",
                    description="更新後のバージョンを確認"
                )
            ]
        else:
            raise Exception(f"Unsupported OS type: {os_type}")
    
    def execute_step(self, hostname: str, step: ExecutionStep) -> str:
        """
        Execute a single step
        
        Args:
            hostname: Target host
            step: ExecutionStep to execute
            
        Returns:
            Command output
        """
        try:
            result = self.ssh.execute_command(hostname, step.command)
            step.result = result
            step.executed = True
            return result
        except Exception as e:
            error_msg = f"実行エラー: {str(e)}"
            step.result = error_msg
            step.executed = True
            return error_msg
    
    def _extract_json(self, text: str) -> str:
        """Extract JSON from LLM response"""
        import re
        text = text.strip()
        
        # Try to find JSON object
        json_pattern = r'\{[\s\S]*\}'
        match = re.search(json_pattern, text)
        
        if match:
            return match.group(0)
        
        # Try markdown code block
        if text.startswith('```json'):
            return text[7:-3]
        if text.startswith('```'):
            return text[3:-3]
        
        return text
