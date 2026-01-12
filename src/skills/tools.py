tools = [
    {
        "type": "function",
        "function": {
            "name": "check_package_version",
            "description": "检查指定主机上软件包的当前版本",
            "parameters": {
                "type": "object",
                "properties": {
                    "hostname": {
                        "type": "string", 
                        "description": "目标主机名（如 server2）"
                    },
                    "package_name": {
                        "type": "string", 
                        "description": "软件包名称（如 libcaca）"
                    }
                },
                "required": ["hostname", "package_name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "apply_security_patch",
            "description": "在指定主机上应用安全补丁并升级软件包",
            "parameters": {
                "type": "object",
                "properties": {
                    "hostname": {
                        "type": "string", 
                        "description": "目标主机名（如 server2）"
                    },
                    "package_name": {
                        "type": "string", 
                        "description": "软件包名称（如 libcaca）"
                    }
                },
                "required": ["hostname", "package_name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "verify_patch",
            "description": "验证补丁是否成功应用",
            "parameters": {
                "type": "object",
                "properties": {
                    "hostname": {
                        "type": "string", 
                        "description": "目标主机名（如 server2）"
                    },
                    "package_name": {
                        "type": "string", 
                        "description": "软件包名称（如 libcaca）"
                    }
                },
                "required": ["hostname", "package_name"]
            }
        }
    }
]
