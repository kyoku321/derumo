COMMAND_DECISION_PROMPT = """
あなたはLinuxシステム管理者です。セキュリティパッチ適用のために適切なコマンドを提案してください。

タスク: {task_description}
対象ホスト: {hostname} (OS: {os_type})
パッケージ: {package_name}

以下のステップで実行するコマンドを提案してください：
1. 現在のパッケージバージョン確認コマンド
2. パッケージ更新コマンド  
3. 更新後の確認コマンド

注意事項：
- OS が ubuntu/debian の場合は apt コマンドを使用
- OS が centos/rhel/amzn の場合は yum コマンドを使用
- sudo が必要な場合は含める
- apt の場合は DEBIAN_FRONTEND=noninteractive を使用

JSON形式で返してください（他のテキストは不要）：
{{
  "steps": [
    {{
      "step_number": 1,
      "action": "check_version",
      "command": "dpkg -l | grep {package_name}",
      "description": "現在のバージョンを確認します"
    }},
    {{
      "step_number": 2,
      "action": "update_package",
      "command": "sudo DEBIAN_FRONTEND=noninteractive apt-get update && sudo DEBIAN_FRONTEND=noninteractive apt-get install -y {package_name}",
      "description": "パッケージを最新版に更新します"
    }},
    {{
      "step_number": 3,
      "action": "verify_update",
      "command": "dpkg -l | grep {package_name}",
      "description": "更新後のバージョンを確認します"
    }}
  ]
}}
"""
