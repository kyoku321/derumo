from typing import Dict, List
from src.models.email import EmailParseResult

class Messages:
    @staticmethod
    def create_skip_message(result: EmailParseResult) -> str:
        return (
            f"🔵 *风险等级 {result.risk_level} - 无需处理*\n\n"
            f"风险等级低于 5，按照策略无需采取行动。\n"
            f"可以忽略此漏洞。"
        )
    
    @staticmethod
    def create_confirmation_blocks(result: EmailParseResult) -> List[Dict]:
        host_options = [
            {
                "text": {
                    "type": "plain_text",
                    "text": host
                },
                "value": host
            }
            for host in result.target_hosts
        ]
        
        return [
            {
                "type": "header",
                "text": {
                    "type": "plain_text",
                    "text": f"🔴 需要立即处理的安全漏洞 (风险等级 {result.risk_level})"
                }
            },
            {
                "type": "section",
                "fields": [
                    {
                        "type": "mrkdwn",
                        "text": f"*漏洞 ID:* {result.vulnerability_id}"
                    },
                    {
                        "type": "mrkdwn",
                        "text": f"*CVE ID:* {result.cve_id}"
                    },
                    {
                        "type": "mrkdwn",
                        "text": f"*目标主机:* {', '.join(result.target_hosts)}"
                    },
                    {
                        "type": "mrkdwn",
                        "text": f"*软件包:* {result.package_name}"
                    },
                    {
                        "type": "mrkdwn",
                        "text": f"*期限:* {result.deadline}"
                    },
                    {
                        "type": "mrkdwn",
                        "text": f"*CVSS:* {result.cvss_score}"
                    }
                ]
            },
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": f"*标题:* {result.title}"
                }
            },
            {
                "type": "divider"
            },
            {
                "type": "input",
                "block_id": "host_select",
                "element": {
                    "type": "static_select",
                    "placeholder": {
                        "type": "plain_text",
                        "text": "选择目标主机"
                    },
                    "options": host_options
                },
                "label": {
                    "type": "plain_text",
                    "text": "目标主机"
                }
            },
            {
                "type": "input",
                "block_id": "package_input",
                "element": {
                    "type": "plain_text_input",
                    "placeholder": {
                        "type": "plain_text",
                        "text": "软件包名称"
                    },
                    "initial_value": result.package_name
                },
                "label": {
                    "type": "plain_text",
                    "text": "软件包名称"
                }
            },
            {
                "type": "actions",
                "elements": [
                    {
                        "type": "button",
                        "text": {
                            "type": "plain_text",
                            "text": "✅ 执行补丁"
                        },
                        "style": "primary",
                        "action_id": "execute_patch"
                    },
                    {
                        "type": "button",
                        "text": {
                            "type": "plain_text",
                            "text": "❌ 取消"
                        },
                        "style": "danger",
                        "action_id": "cancel_patch"
                    }
                ]
            }
        ]
    
    @staticmethod
    def create_executing_blocks() -> List[Dict]:
        return [
            {
                "type": "context",
                "elements": [
                    {
                        "type": "mrkdwn",
                        "text": "⏳ 正在执行安全补丁操作..."
                    }
                ]
            },
            {
                "type": "actions",
                "elements": [
                    {
                        "type": "button",
                        "text": {
                            "type": "plain_text",
                            "text": "⏳ 执行中..."
                        },
                        "style": "primary",
                        "action_id": "executing"
                    }
                ]
            }
        ]
    
    @staticmethod
    def create_completed_blocks() -> List[Dict]:
        return [
            {
                "type": "context",
                "elements": [
                    {
                        "type": "mrkdwn",
                        "text": "✅ 安全补丁操作已完成"
                    }
                ]
            },
            {
                "type": "actions",
                "elements": [
                    {
                        "type": "button",
                        "text": {
                            "type": "plain_text",
                            "text": "✅ 已完成"
                        },
                        "style": "primary",
                        "action_id": "completed"
                    }
                ]
            }
        ]
