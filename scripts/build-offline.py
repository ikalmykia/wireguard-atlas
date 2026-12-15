"""Bundle the public snapshot and static code into an offline HTML."""
from pathlib import Path
import json
root=Path(__file__).resolve().parents[1]
html=(root/"index.html").read_text()
html=html.replace("script-src 'self'; style-src 'self'; connect-src 'self' https://dns.google","script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'none'")
html=html.replace('<link rel="stylesheet" href="assets/styles.css">',"<style>"+(root/"assets/styles.css").read_text()+"</style>")
snapshot=json.dumps(json.loads((root/"data/services.json").read_text()),ensure_ascii=True).replace("<","\\u003c")
html=html.replace('<script src="assets/cidr.js"></script>',"<script>globalThis.ATLAS_OFFLINE_DATA="+snapshot+";</script><script src=\"assets/cidr.js\"></script>")
for name in ("cidr","config","catalog","i18n","analyze","analyzer-ui","atlas"):
    code=(root/f"assets/{name}.js").read_text().replace("</script","<\\/script")
    html=html.replace(f'<script src="assets/{name}.js"></script>',"<script>"+code+"</script>")
(root/"_site/offline.html").write_text(html)
