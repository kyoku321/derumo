class VulnerabilityInfo:
    def __init__(self, vulnerability_id, title, risk_level, **kwargs):
        self.vulnerability_id = vulnerability_id
        self.title = title
        self.risk_level = risk_level

def test_filtering_logic():
    # Mock vulnerabilities
    vulns = [
        VulnerabilityInfo(
            vulnerability_id="VULN-1",
            title="【更新】Linux Kernelの脆弱性",
            risk_level=5,
            cve_id="CVE-2023-1234",
            target_hosts=["host1"],
            package_name="kernel",
            deadline="2024-01-01",
            cvss_score="9.8"
        ),
        VulnerabilityInfo(
            vulnerability_id="VULN-2",
            title="【初報】OpenSSLの脆弱性",
            risk_level=3,
            cve_id="CVE-2023-5678",
            target_hosts=["host2"],
            package_name="openssl",
            deadline="2024-01-01",
            cvss_score="5.0"
        ),
        VulnerabilityInfo(
            vulnerability_id="VULN-3",
            title="【初報】Nginxの脆弱性",
            risk_level=5,
            cve_id="CVE-2023-9012",
            target_hosts=["host3"],
            package_name="nginx",
            deadline="2024-01-01",
            cvss_score="10.0"
        ),
        VulnerabilityInfo(
            vulnerability_id="VULN-4",
            title="Glibcの脆弱性",
            risk_level=4,
            cve_id="CVE-2023-3456",
            target_hosts=["host4"],
            package_name="glibc",
            deadline="2024-01-01",
            cvss_score="6.0"
        )
    ]

    print("--- Filtering Logic Test ---")
    
    filtered_vulns = []
    for vuln in vulns:
        title = vuln.title
        risk = vuln.risk_level
        
        print(f"Checking: {title} (Risk: {risk})")
        
        # 1. Ignore if title contains "更新"
        if "更新" in title:
            print(f"  -> Ignored (Keyword: 更新)")
            continue
        
        # 2. Ignore if title contains "初報" and risk is 1-4
        if "初報" in title and risk < 5:
            print(f"  -> Ignored (Keyword: 初報, Risk < 5)")
            continue
        
        filtered_vulns.append(vuln)
        print(f"  -> Kept")

    print("\nResults:")
    for v in filtered_vulns:
        print(f"- {v.title} (Risk: {v.risk_level})")

    # Expectations:
    # VULN-1: Ignored (更新)
    # VULN-2: Ignored (初報 AND Risk 3)
    # VULN-3: Kept (初報 BUT Risk 5)
    # VULN-4: Kept (No keyword)
    
    kept_ids = [v.vulnerability_id for v in filtered_vulns]
    assert "VULN-1" not in kept_ids
    assert "VULN-2" not in kept_ids
    assert "VULN-3" in kept_ids
    assert "VULN-4" in kept_ids
    
    print("\n✅ Assertion passed!")

if __name__ == "__main__":
    test_filtering_logic()
