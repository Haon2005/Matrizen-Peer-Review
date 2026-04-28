import os
import subprocess
import webbrowser
import http.server
import socketserver
import time
from bs4 import BeautifulSoup

# Get current directory
base_dir = os.path.dirname(os.path.abspath(__file__))
site_dir = os.path.join(base_dir, "docs")

print("\n" + "="*50)
print("MULTILINGUAL WEBSITE BUILDER")
print("="*50)

# =============================================================
# STEP 1: RENDER QUARTO
# =============================================================

profiles = ["deutsch", "english"]
print(f"\n[STEP 1] Rendering {len(profiles)} language(s)...")

for i, profile in enumerate(profiles, 1):
    print(f"\n  [{i}/{len(profiles)}] Rendering '{profile}'...")
    print("  " + "-"*40)

    process = subprocess.Popen(
        ["quarto", "render", "--profile", profile],
        cwd=base_dir,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    for line in (process.stdout or []):
        print(f"    {line}", end="")
    process.wait()

    print("  " + "-"*40)
    if process.returncode == 0:
        print(f"  [{i}/{len(profiles)}] '{profile}' — done.")
    else:
        print(f"  [{i}/{len(profiles)}] '{profile}' — ERROR! Aborting.")
        exit(1)

print("\n[STEP 1] All languages rendered.")

# =============================================================
# STEP 2: ADD LANGUAGE DROPDOWN
# =============================================================

print("\n[STEP 2] Adding language dropdown...")

new_html = r'''<ul class="navbar-nav navbar-nav-scroll ms-auto">
  <li class="nav-item dropdown">
    <a class="nav-link dropdown-toggle" href="#" id="languageDropdown" role="button" data-bs-toggle="dropdown" aria-expanded="false">
      <i class="bi bi-globe"></i>
    </a>
    <ul class="dropdown-menu dropdown-menu-end" aria-labelledby="languageDropdown">
      <li><a class="dropdown-item" href="javascript:void(0)" onclick="(function(){ var url = window.location.href; var newUrl = url.replace(/\/(en|de)\//, '/de/'); window.location.href = (newUrl !== url) ? newUrl : '/de/'; })()">Deutsch</a></li>
      <li><a class="dropdown-item" href="javascript:void(0)" onclick="(function(){ var url = window.location.href; var newUrl = url.replace(/\/(en|de)\//, '/en/'); window.location.href = (newUrl !== url) ? newUrl : '/en/'; })()">English</a></li>
    </ul>
  </li>
</ul>'''

html_files = [
    os.path.join(root, filename)
    for root, _, files in os.walk(site_dir)
    for filename in files
    if filename.endswith(".html")
]
total_files = len(html_files)
print(f"  Found {total_files} HTML file(s).")

updated = 0
for i, filepath in enumerate(html_files, 1):
    rel_path = os.path.relpath(filepath, site_dir)
    print(f"  [{i}/{total_files}] {rel_path}", end=" ")

    with open(filepath, "r", encoding="utf-8") as f:
        soup = BeautifulSoup(f, "html.parser")

    navbar = soup.find("ul", class_="navbar-nav navbar-nav-scroll ms-auto")

    if navbar and not navbar.find("a", id="languageDropdown"):
        new_navbar = BeautifulSoup(new_html, "html.parser").find("ul")
        assert new_navbar is not None
        navbar.replace_with(new_navbar)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(str(soup))
        updated += 1
        print("— updated")
    else:
        print("— skipped")

print(f"\n[STEP 2] Done. {updated}/{total_files} file(s) updated.")

# =============================================================
# STEP 3: START PREVIEW SERVER
# =============================================================

print("\n[STEP 3] Starting preview server...")

os.chdir(site_dir)
PORT = 8000

socketserver.TCPServer.allow_reuse_address = True
Handler = http.server.SimpleHTTPRequestHandler

print(f"  > http://localhost:{PORT}/de/")
print(f"  > Press CTRL+C to stop\n")

time.sleep(1)
webbrowser.open(f"http://localhost:{PORT}/de/")

try:
    with socketserver.TCPServer(("", PORT), Handler) as httpd:
        httpd.serve_forever()
except KeyboardInterrupt:
    print("\n\nServer stopped.")
