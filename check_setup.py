#!/usr/bin/env python3

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.config import Config

def check_config():
    print("检查配置...")
    try:
        Config.validate()
        print("✅ 配置验证通过")
        print(f"   - LLM API URL: {Config.LLM_API_URL}")
        print(f"   - LLM Model: {Config.LLM_MODEL}")
        print(f"   - SSH Username: {Config.SSH_USERNAME}")
        return True
    except ValueError as e:
        print(f"❌ 配置错误: {e}")
        return False

def check_hosts_config():
    print("\n检查主机配置...")
    try:
        import json
        with open("data/hosts.json", "r", encoding="utf-8") as f:
            hosts = json.load(f)
        print(f"✅ 找到 {len(hosts)} 台主机配置:")
        for hostname, config in hosts.items():
            print(f"   - {hostname}: {config['hostname']} ({config['os_type']})")
        return True
    except Exception as e:
        print(f"❌ 主机配置错误: {e}")
        return False

def check_dependencies():
    print("\n检查依赖...")
    missing = []
    
    dependencies = [
        "slack_bolt",
        "slack_sdk",
        "paramiko",
        "requests",
        "urllib3",
        "dotenv",
        "pydantic"
    ]
    
    for dep in dependencies:
        try:
            __import__(dep.replace("-", "_"))
        except ImportError:
            missing.append(dep)
    
    if missing:
        print(f"❌ 缺少依赖: {', '.join(missing)}")
        print("请运行: pip install -r requirements.txt")
        return False
    else:
        print("✅ 所有依赖已安装")
        return True

def test_llm_connection():
    print("\n测试 LLM 连接...")
    try:
        from src.llm.client import LLMClient
        client = LLMClient()
        
        messages = [{"role": "user", "content": "Hello, please respond with 'OK'"}]
        response = client.chat_completion(messages, temperature=0.0, enable_thinking=False)
        
        if "OK" in response or "ok" in response.lower():
            print("✅ LLM 连接成功")
            return True
        else:
            print(f"⚠️ LLM 响应异常: {response}")
            return False
    except Exception as e:
        print(f"❌ LLM 连接失败: {e}")
        return False

def test_email_parser():
    print("\n测试邮件解析器...")
    try:
        from src.llm.client import LLMClient
        from src.parser.email_parser import EmailParser
        
        llm_client = LLMClient()
        parser = EmailParser(llm_client)
        
        sample_email = """
        #情報セキュリティ管理プラットフォーム（ISMP）からの自動通知です。

        【システム名】
        AggPF試験ツール環境

        【リスクレベル】
        5

        【対象ホスト】
        server2

        ■脆弱性ID　　：62055
        ■タイトル　　：Ubuntu 24.04 LTS などの libcaca にサービス妨害の問題
        ■CVE ID：
        　CVE-2022-0856
        """
        
        result = parser.parse(sample_email)
        
        print(f"✅ 邮件解析成功:")
        print(f"   - 风险等级: {result.risk_level}")
        print(f"   - 脆弱性ID: {result.vulnerability_id}")
        print(f"   - 目标主机: {result.target_hosts}")
        print(f"   - 软件包: {result.package_name}")
        return True
    except Exception as e:
        print(f"❌ 邮件解析失败: {e}")
        return False

def main():
    print("=" * 50)
    print("Security Patch Bot - 诊断工具")
    print("=" * 50)
    
    results = []
    
    results.append(check_config())
    results.append(check_hosts_config())
    results.append(check_dependencies())
    
    if all(results[:3]):
        results.append(test_llm_connection())
        results.append(test_email_parser())
    
    print("\n" + "=" * 50)
    print(f"诊断完成: {sum(results)}/{len(results)} 项通过")
    print("=" * 50)
    
    if all(results):
        print("\n✅ 所有检查通过！可以运行 bot:")
        print("   python src/main.py")
    else:
        print("\n❌ 部分检查失败，请解决上述问题后再运行 bot")
    
    return 0 if all(results) else 1

if __name__ == "__main__":
    sys.exit(main())
