import json
from src.llm.client import LLMClient
from src.llm.prompts import AGENT_SYSTEM_PROMPT
from src.skills.ssh_operations import SSHManager
from src.skills.tools import tools

class AgentExecutor:
    def __init__(self, llm_client: LLMClient, ssh_manager: SSHManager):
        self.llm = llm_client
        self.ssh = ssh_manager
    
    def execute(self, user_message: str, thread_callback: callable):
        messages = [
            {
                "role": "system",
                "content": AGENT_SYSTEM_PROMPT
            },
            {
                "role": "user",
                "content": user_message
            }
        ]
        
        try:
            thread_callback("🤖 正在分析任务...")
            
            response = self.llm.chat_completion(
                messages=messages,
                temperature=0.0,
                enable_thinking=True
            )
            
            messages.append({"role": "assistant", "content": response})
            
            tool_calls = self._parse_tool_calls(response)
            
            if tool_calls:
                for tool_call in tool_calls:
                    function_name = tool_call["name"]
                    arguments = tool_call["arguments"]
                    
                    result = self._execute_function(function_name, arguments, thread_callback)
                    
                    messages.append({
                        "role": "tool",
                        "name": function_name,
                        "content": result
                    })
                
                final_response = self.llm.chat_completion(
                    messages=messages,
                    temperature=0.0,
                    enable_thinking=True
                )
                
                thread_callback(f"✅ 任务完成：\n{final_response}")
            else:
                thread_callback(f"ℹ️ {response}")
        
        except Exception as e:
            thread_callback(f"❌ 执行失败: {str(e)}")
    
    def _parse_tool_calls(self, response: str) -> list:
        tool_calls = []
        
        patterns = [
            r'func_call\(([^)]+)\)',
            r'tool_call:\s*(\{[^}]+\})',
            r'调用函数：([^{]+)\(([^)]+)\)'
        ]
        
        import re
        for pattern in patterns:
            matches = re.findall(pattern, response)
            for match in matches:
                if isinstance(match, tuple):
                    func_name = match[0].strip(' "')
                    args_str = match[1] if len(match) > 1 else "{}"
                else:
                    parts = match.split('(', 1)
                    func_name = parts[0].strip(' "')
                    args_str = parts[1] if len(parts) > 1 else "{}"
                
                try:
                    args_str = args_str.strip(' {}"\'')
                    if args_str:
                        args = json.loads('{' + args_str + '}')
                    else:
                        args = {}
                    
                    tool_calls.append({
                        "name": func_name,
                        "arguments": args
                    })
                except:
                    continue
        
        return tool_calls
    
    def _execute_function(self, function_name: str, arguments: dict, callback: callable) -> str:
        callback(f"🔧 正在执行 `{function_name}` 参数: {arguments}")
        
        try:
            if function_name == "check_package_version":
                result = self.ssh.check_package_version(
                    hostname=arguments["hostname"],
                    package_name=arguments["package_name"]
                )
                callback(f"📊 版本检查结果：\n```\n{result}\n```")
                return result
            
            elif function_name == "apply_security_patch":
                callback(f"⚙️ 正在应用安全补丁...")
                result = self.ssh.apply_patch(
                    hostname=arguments["hostname"],
                    package_name=arguments["package_name"]
                )
                callback(f"🔧 补丁应用结果：\n```\n{result}\n```")
                return result
            
            elif function_name == "verify_patch":
                callback(f"✓ 正在验证补丁...")
                result = self.ssh.verify_patch(
                    hostname=arguments["hostname"],
                    package_name=arguments["package_name"]
                )
                callback(f"✔️ 验证结果：\n```\n{result}\n```")
                return result
            
            else:
                return f"Unknown function: {function_name}"
        
        except Exception as e:
            error_msg = f"函数执行失败: {str(e)}"
            callback(f"❌ {error_msg}")
            return error_msg
