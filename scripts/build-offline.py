"""Bundle the public snapshot and static code into an offline HTML."""
from pathlib import Path
import json
import re
root=Path(__file__).resolve().parents[1]
html=(root/"index.html").read_text()
html=html.replace("script-src 'self'; style-src 'self'; connect-src 'self' https://dns.google","script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'none'")
html=re.sub(r'<link rel="stylesheet" href="assets/styles\.css(?:\?[^"]*)?">',lambda _: "<style>"+(root/"assets/styles.css").read_text()+"</style>",html)
snapshot=json.dumps(json.loads((root/"data/services.json").read_text()),ensure_ascii=True).replace("<","\\u003c")
html=re.sub(r'<script src="assets/cidr\.js(?:\?[^"]*)?"></script>',lambda m: "<script>globalThis.ATLAS_OFFLINE_DATA="+snapshot+";</script>"+m.group(0),html)
for name in ("cidr","config","catalog","i18n","analyze","analyzer-ui","atlas"):
    code=(root/f"assets/{name}.js").read_text().replace("</script","<\\/script")
    html=re.sub(r'<script src="assets/'+re.escape(name)+r'\.js(?:\?[^"]*)?"></script>',lambda _: "<script>"+code+"</script>",html)
(root/"_site/offline.html").write_text(html)
