from typing import Dict, List, Optional
from src.models.email import VulnerabilityInfo

class Messages:
    @staticmethod
    def create_skip_message(vuln: VulnerabilityInfo) -> str:
        """Create message for low-risk vulnerabilities (level 1-4)"""
        return (
            f"🔵 **リスクレベル {vuln.risk_level} - 対応不要**\n\n"
            f"脆弱性ID: {vuln.vulnerability_id}\n"
            f"タイトル: {vuln.title}\n\n"
            f"リスクレベル{vuln.risk_level}は無視できます。"
        )
    
    @staticmethod
    def create_confirmation_blocks(vuln: VulnerabilityInfo) -> List[Dict]:
        """Create interactive confirmation blocks for high-risk vulnerabilities"""
        host_options = [
            {
                "text": {
                    "type": "plain_text",
                    "text": host
                },
                "value": host
            }
            for host in vuln.target_hosts
        ]
        
        return [
            {
                "type": "header",
                "text": {
                    "type": "plain_text",
                    "text": f"🔴 緊急対応が必要 (リスクレベル {vuln.risk_level})"
                }
            },
            {
                "type": "section",
                "fields": [
                    {
                        "type": "mrkdwn",
                        "text": f"*脆弱性ID:* {vuln.vulnerability_id}"
                    },
                    {
                        "type": "mrkdwn",
                        "text": f"*CVE ID:* {vuln.cve_id}"
                    },
                    {
                        "type": "mrkdwn",
                        "text": f"*対象ホスト:* {', '.join(vuln.target_hosts)}"
                    },
                    {
                        "type": "mrkdwn",
                        "text": f"*パッケージ:* {vuln.package_name}"
                    },
                    {
                        "type": "mrkdwn",
                        "text": f"*対策期限:* {vuln.deadline}"
                    },
                    {
                        "type": "mrkdwn",
                        "text": f"*CVSS:* {vuln.cvss_score}"
                    }
                ]
            },
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": f"*タイトル:* {vuln.title}"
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
                    "action_id": "host_select_action",
                    "placeholder": {
                        "type": "plain_text",
                        "text": "対象ホストを選択"
                    },
                    "options": host_options
                },
                "label": {
                    "type": "plain_text",
                    "text": "対象ホスト"
                }
            },
            {
                "type": "input",
                "block_id": "package_input",
                "element": {
                    "type": "plain_text_input",
                    "action_id": "package_input_action",
                    "placeholder": {
                        "type": "plain_text",
                        "text": "パッケージ名"
                    },
                    "initial_value": vuln.package_name
                },
                "label": {
                    "type": "plain_text",
                    "text": "パッケージ名"
                }
            },
            {
                "type": "actions",
                "elements": [
                    {
                        "type": "button",
                        "text": {
                            "type": "plain_text",
                            "text": "✅ 補丁修復を開始"
                        },
                        "value": vuln.vulnerability_id,
                        "style": "primary",
                        "action_id": "execute_patch"
                    },
                    {
                        "type": "button",
                        "text": {
                            "type": "plain_text",
                            "text": "❌ キャンセル"
                        },
                        "style": "danger",
                        "action_id": "cancel_patch"
                    }
                ]
            }
        ]
    
    @staticmethod
    def create_step_confirmation_blocks(step_info: Dict, current_step: int, total_steps: int, previous_result: Optional[str] = None) -> List[Dict]:
        """Create confirmation blocks for individual command execution step"""
        blocks = []
        
        # Show previous step result if available
        if previous_result:
            blocks.append({
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": f"*前回の実行結果:*\n```\n{previous_result[:500]}{'...' if len(previous_result) > 500 else ''}\n```"
                }
            })
            blocks.append({"type": "divider"})
        
        # Current step info
        blocks.extend([
            {
                "type": "header",
                "text": {
                    "type": "plain_text",
                    "text": f"ステップ {current_step}/{total_steps}: {step_info['description']}"
                }
            },
            {
                "type": "section",
                "fields": [
                    {
                        "type": "mrkdwn",
                        "text": f"*アクション:* {step_info['action']}"
                    },
                    {
                        "type": "mrkdwn",
                        "text": f"*コマンド:*\n```{step_info['command']}```"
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
                            "text": "✅ 実行する"
                        },
                        "value": str(current_step),
                        "style": "primary",
                        "action_id": "execute_step"
                    },
                    {
                        "type": "button",
                        "text": {
                            "type": "plain_text",
                            "text": "⏭️ スキップ"
                        },
                        "value": str(current_step),
                        "action_id": "skip_step"
                    },
                    {
                        "type": "button",
                        "text": {
                            "type": "plain_text",
                            "text": "❌ 中止"
                        },
                        "style": "danger",
                        "action_id": "abort_execution"
                    }
                ]
            }
        ])
        
        return blocks
    
    @staticmethod
    def create_executing_blocks() -> List[Dict]:
        return [
            {
                "type": "context",
                "elements": [
                    {
                        "type": "mrkdwn",
                        "text": "⏳ コマンドを実行中..."
                    }
                ]
            }
        ]
    
    @staticmethod
    def create_completed_blocks() -> List[Dict]:
        return [
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": "✅ *補丁修復が完了しました*"
                }
            },
            {
                "type": "context",
                "elements": [
                    {
                        "type": "mrkdwn",
                        "text": "全てのステップが正常に実行されました。"
                    }
                ]
            }
        ]
