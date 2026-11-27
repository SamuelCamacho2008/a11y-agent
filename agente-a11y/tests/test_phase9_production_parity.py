"""Unit and regression tests for Phase 1E: Parity between Local and GitHub Pages."""

import json
import re
from pathlib import Path
import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
REPO_ROOT = PROJECT_ROOT.parent if (PROJECT_ROOT.parent / ".github").exists() else PROJECT_ROOT
DOCS_DIR = PROJECT_ROOT / "docs"

def test_nojekyll_files_exist():
    """Verify that .nojekyll exists both in root and docs/ to prevent GitHub Pages Jekyll processing."""
    assert (PROJECT_ROOT / ".nojekyll").exists(), "Root .nojekyll missing"
    assert (DOCS_DIR / ".nojekyll").exists(), "docs/.nojekyll missing"

def test_config_js_exists_and_configured():
    """Verify that config.js exists in root and docs/ with valid structure."""
    for cfg_path in [PROJECT_ROOT / "config.js", DOCS_DIR / "config.js"]:
        assert cfg_path.exists(), f"Configuration file {cfg_path} missing"
        content = cfg_path.read_text(encoding="utf-8")
        assert "window.A11Y_CONFIG" in content
        assert "apiEndpoint" in content
        assert "backendTimeoutMs: 120000" in content
        assert "enableClientFallback" in content
        assert "isProduction" in content

def test_render_backend_configuration_matches_frontend():
    """Keep the Render API service and both frontend configs aligned."""
    render_config = (PROJECT_ROOT / "render.yaml").read_text(encoding="utf-8")
    expected_endpoint = "https://a11y-agent-api-samuelcamacho2008.onrender.com"

    assert "name: a11y-agent-api-samuelcamacho2008" in render_config
    assert "healthCheckPath: /api/health" in render_config
    for config_path in [PROJECT_ROOT / "config.js", DOCS_DIR / "config.js"]:
        assert expected_endpoint in config_path.read_text(encoding="utf-8")

def test_playwright_version_matches_docker_image():
    """Keep Playwright's Python package aligned with the bundled Chromium version."""
    dockerfile = (PROJECT_ROOT / "Dockerfile").read_text(encoding="utf-8")
    requirements = (PROJECT_ROOT / "requirements.txt").read_text(encoding="utf-8")

    image_match = re.search(r"playwright/python:v([0-9.]+)-jammy", dockerfile)
    package_match = re.search(r"^playwright==([0-9.]+)$", requirements, re.MULTILINE)

    assert image_match, "Playwright Docker image version is missing"
    assert package_match, "Playwright dependency must be pinned to an exact version"
    assert package_match.group(1) == image_match.group(1)

def test_subresource_integrity_and_config_in_html():
    """Verify docs/index.html and root index.html have SRI hashes and load config.js."""
    for html_file in [DOCS_DIR / "index.html", PROJECT_ROOT / "index.html"]:
        content = html_file.read_text(encoding="utf-8")
        
        # Verify SRI for axe-core
        assert 'integrity="sha384-uRREz/ppJZIpDhIttoybaVPSlxS7NFe1tCOkH3QVl+H3eM2aL90a140yzYKYh8TA"' in content, (
            f"axe-core SRI hash missing in {html_file}"
        )
        assert 'crossorigin="anonymous"' in content

        # Verify SRI for JSZip
        assert 'integrity="sha384-+mbV2IY1Zk/X1p/nWllGySJSUN8uMs+gUAN10Or95UBH0fpj6GfKgPmgC5EXieXG"' in content, (
            f"JSZip SRI hash missing in {html_file}"
        )

        # Verify config.js script load (relative path)
        assert 'config.js?v=1.2.2"' in content, f"config.js missing in {html_file}"

def test_no_insecure_mixed_content_http():
    """Verify no active mixed-content http:// resources are referenced in production index.html."""
    content = (DOCS_DIR / "index.html").read_text(encoding="utf-8")
    
    # Match script, img, link, iframe with http:// (not localhost)
    insecure_tags = re.findall(r'<(?:script|img|link|iframe)[^>]+(?:src|href)=["\']http://(?!localhost|127\.0\.0\.1)[^"\']+["\']', content, re.IGNORECASE)
    assert len(insecure_tags) == 0, f"Found insecure HTTP resources: {insecure_tags}"

def test_external_links_have_rel_noopener():
    """Verify that all target="_blank" links include rel="noopener" to prevent window.opener vulnerabilities."""
    content = (DOCS_DIR / "index.html").read_text(encoding="utf-8")
    blank_links_without_noopener = re.findall(r'<a\s+[^>]*target=["\']_blank["\'](?!>[^<]*</a>)[^>]*(?!rel=["\'][^"\']*noopener[^"\']*["\'])[^>]*>', content)
    # Validate each blank link specifically
    for link in re.finditer(r'<a\b[^>]*target=["\']_blank["\'][^>]*>', content):
        tag = link.group(0)
        assert 'rel="noopener' in tag or "rel='noopener" in tag or 'rel="noreferrer' in tag, f"Link missing rel='noopener': {tag}"

def test_tabs_wai_aria_accessibility_pattern():
    """Verify accessible tabs contract (role=tablist, role=tab, role=tabpanel, aria-selected, aria-controls)."""
    content = (DOCS_DIR / "index.html").read_text(encoding="utf-8")
    
    assert 'role="tablist"' in content
    assert 'role="tab"' in content
    assert 'role="tabpanel"' in content
    assert 'aria-selected="true"' in content
    assert 'aria-controls=' in content
    assert 'aria-labelledby=' in content
    
    # Confirm obsolete coverage tab was completely purged
    assert 'id="tab-coverage"' not in content
    assert 'id="panel-coverage"' not in content
    assert 'Mapa de Cobertura' not in content

def test_cloud_report_uses_api_findings_and_does_not_claim_taw_score():
    for html_file in [DOCS_DIR / "index.html", PROJECT_ROOT / "index.html"]:
        content = html_file.read_text(encoding="utf-8")
        assert "Array.isArray(cloudReport.all_findings)" in content
        assert "cloudReport.summary" in content
        assert "dismiss_cookies:" in content
        assert "Rastreo Spider (no disponible todavía)" in content
        assert "Puntaje TAW" not in content

def test_deploy_workflow_configuration():
    """Verify GitHub Actions Pages deployment workflow."""
    workflow = REPO_ROOT / ".github" / "workflows" / "deploy-pages.yml"
    assert workflow.exists()
    content = workflow.read_text(encoding="utf-8")
    assert "upload-pages-artifact" in content
    assert "deploy-pages" in content
    assert "branches:\n      - main" in content or "branches: [ main ]" in content or "branches:\n      - 'main'" in content

def test_pwa_manifest_icons_sw_and_ios_meta():
    """Verify PWA manifest.json, sw.js, PNG icons, iOS meta tags, and safe-area CSS exist and stay synced."""
    for folder in [PROJECT_ROOT, DOCS_DIR, REPO_ROOT, REPO_ROOT / "docs", REPO_ROOT / "docs" / "agente-a11y"]:
        manifest_path = folder / "manifest.json"
        sw_path = folder / "sw.js"
        html_path = folder / "index.html"
        assert manifest_path.exists(), f"manifest.json missing in {folder}"
        assert sw_path.exists(), f"sw.js missing in {folder}"
        assert (folder / "icon-192.png").exists(), f"icon-192.png missing in {folder}"
        assert (folder / "icon-512.png").exists(), f"icon-512.png missing in {folder}"
        assert (folder / "apple-touch-icon.png").exists(), f"apple-touch-icon.png missing in {folder}"

        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        assert manifest["name"] == "A11y Agent"
        assert manifest["short_name"] == "A11y Agent"
        assert manifest["start_url"] == "./index.html"
        assert manifest["display"] == "standalone"
        sizes = {icon["sizes"] for icon in manifest["icons"]}
        assert "192x192" in sizes and "512x512" in sizes

        sw_content = sw_path.read_text(encoding="utf-8")
        assert "./index.html" in sw_content
        assert "./manifest.json" in sw_content

        html_content = html_path.read_text(encoding="utf-8")
        assert 'rel="manifest" href="./manifest.json"' in html_content
        assert 'name="apple-mobile-web-app-capable" content="yes"' in html_content
        assert 'name="apple-mobile-web-app-status-bar-style"' in html_content
        assert 'name="apple-mobile-web-app-title" content="A11y Agent"' in html_content
        assert 'rel="apple-touch-icon"' in html_content and './apple-touch-icon.png"' in html_content
        assert "viewport-fit=cover" in html_content
        assert "env(safe-area-inset-top)" in html_content
        assert "navigator.serviceWorker.register('./sw.js'" in html_content

