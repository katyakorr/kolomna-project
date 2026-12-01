"""Создание одного автономного HTML из GLB, постера и локального model-viewer."""
from pathlib import Path
import base64,json,re
OUT=Path(__file__).resolve().parent
bundle_path=Path('/tmp/kolomna-model-viewer-3.5.0.min.js')
if bundle_path.exists():
 bundle=bundle_path.read_text()
else:
 existing=(OUT/'preview.html').read_text()
 match=re.search(r'<script type="module">([\s\S]*?)</script>',existing)
 if not match:raise RuntimeError('Нужен существующий preview.html или локальный пакет model-viewer 3.5.0')
 bundle=match.group(1)
bundle=re.sub(r'\n?//# sourceMappingURL=.*','',bundle)
assert '</script' not in bundle.lower()
notices=[m.group(0) for m in re.finditer(r'/\*[\s\S]*?\*/',bundle) if any(s in m.group(0).lower() for s in ['copyright','@license','spdx'])]
notice_path=OUT/'VIEWER-NOTICES.txt'
extra_license=''
if notice_path.exists():
 previous=notice_path.read_text()
 marker='Full text of the BSD-3-Clause'
 if marker in previous:extra_license='\n\n'+previous[previous.index(marker):]
(OUT/'VIEWER-NOTICES.txt').write_text('Google model-viewer 3.5.0\nhttps://github.com/google/model-viewer\nSource: https://unpkg.com/@google/model-viewer@3.5.0/dist/model-viewer.min.js\n\nOriginal license notices retained in the bundled viewer:\n\n'+'\n\n'.join(notices)+extra_license)
metrics=json.loads((OUT/'metrics.json').read_text())
model='data:model/gltf-binary;base64,'+base64.b64encode((OUT/'marinkina-tower.glb').read_bytes()).decode()
poster='data:image/webp;base64,'+base64.b64encode((OUT/'poster.webp').read_bytes()).decode()
html='''<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Маринкина башня — 3D-проба · версия 2</title><style>
:root{color-scheme:light;--ink:#283537;--muted:#6f7978;--line:#deded4}*{box-sizing:border-box}body{margin:0;background:#f7f5ef;font:16px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;color:var(--ink)}main{max-width:1220px;margin:auto;padding:36px}.eyebrow{font-size:11px;letter-spacing:.16em;color:var(--muted);text-transform:uppercase}.intro{display:flex;justify-content:space-between;gap:36px;align-items:end;margin:14px 0 25px}h1{font-size:clamp(28px,4vw,46px);line-height:1.08;letter-spacing:-.04em;font-weight:550;margin:0}.intro p{font-size:14px;max-width:350px;margin:0;color:var(--muted)}.stage{position:relative;background:#eeefe9;border-radius:22px;overflow:hidden;border:1px solid var(--line)}model-viewer{display:block;width:100%;height:min(65vh,620px);min-height:420px;--poster-color:#eeefe9;touch-action:pan-y}.status{position:absolute;top:15px;left:20px;font-size:12px;color:var(--muted);z-index:2}.toolbar{display:flex;justify-content:space-between;gap:20px;align-items:center;margin-top:16px}.controls{display:flex;flex-wrap:wrap;gap:10px}button{font:inherit;font-size:13px;border:1px solid #bec8c2;border-radius:28px;background:transparent;padding:11px 18px;color:var(--ink);cursor:pointer}button[aria-pressed=true]{background:var(--ink);color:#fff;border-color:var(--ink)}button:focus-visible,a:focus-visible{outline:3px solid #7394a0;outline-offset:4px}.hint,.footer{color:var(--muted);font-size:12px}.specs{display:flex;gap:28px;flex-wrap:wrap;border-top:1px solid var(--line);margin-top:25px;padding-top:18px;font-size:13px}.specs strong{font-weight:550}.specs span{color:var(--muted);display:block;font-size:11px;margin-top:3px}.palette{display:flex;gap:8px;align-items:center;margin-left:auto}.swatch{width:21px;height:21px;border-radius:50%;border:1px solid #0000000d}.footer{margin-top:16px}a{color:inherit}@media(max-width:600px){main{padding:24px 16px}.intro,.toolbar{align-items:start;flex-direction:column;gap:13px}model-viewer{height:58vh;min-height:360px}.stage{border-radius:16px}.specs{gap:20px}.palette{margin-left:0}.status{left:13px;top:10px}}
</style></head><body><main><div class="eyebrow">Городские тропы · Коломна · Пробная модель 02</div><div class="intro"><h1>Маринкина башня</h1><p>Мягкий low-poly: тёплая терракота, сине-серая крыша и небольшая кремлёвская диорама.</p></div>
<div class="stage"><div class="status" id="status" role="status" aria-live="polite">Загружается 3D-модель…</div><model-viewer id="viewer" src="%%MODEL%%" poster="%%POSTER%%" alt="Мягкая low-poly модель Маринкиной башни с кремлёвской стеной и зеленью" camera-controls camera-orbit="35deg 65deg 18m" camera-target="0m 3.6m 0m" min-camera-orbit="auto 25deg 10m" max-camera-orbit="auto 85deg 26m" field-of-view="28deg" environment-image="neutral" exposure="1.1" shadow-intensity="1" shadow-softness="1" interaction-prompt="none" touch-action="pan-y" loading="eager"></model-viewer></div>
<div class="toolbar"><div class="controls"><button type="button" id="rotate" aria-pressed="false">Автовращение</button><button type="button" id="reset">Сбросить вид</button></div><div class="hint">Потяните модель для вращения · Колесо или жест для приближения</div></div>
<div class="specs"><div><strong>%%SIZE%% КБ</strong><span>сам файл GLB</span></div><div><strong>%%TRIANGLES%% треугольников</strong><span>геометрия модели</span></div><div><strong>Без текстур</strong><span>цветные матовые материалы</span></div><div class="palette" aria-label="Палитра модели"><i class="swatch" style="background:#ce896e"></i><i class="swatch" style="background:#7394a0"></i><i class="swatch" style="background:#f0e2c5"></i><i class="swatch" style="background:#8eb59d"></i></div></div>
<p class="footer">Модель можно вращать и приближать. Для будущего сайта подготовлен отдельный <a id="download" href="marinkina-tower.glb" download>файл GLB</a>.</p><noscript>Включите JavaScript для просмотра 3D-модели.</noscript></main>
<script type="module">%%BUNDLE%%</script><script type="module">
const viewer=document.getElementById('viewer'),status=document.getElementById('status'),rotate=document.getElementById('rotate'),reset=document.getElementById('reset');
const download=document.getElementById('download');download.href=viewer.getAttribute('src');download.download='marinkina-tower.glb';
const loadStart=performance.now();function ready(){status.textContent='Модель готова · можно вращать';status.dataset.loaded='true';status.dataset.loadMs=String(Math.round(performance.now()-loadStart));}
viewer.addEventListener('load',ready);viewer.addEventListener('error',()=>{status.textContent='3D недоступно в этом браузере — показано изображение модели';status.dataset.loaded='false';});
await customElements.whenDefined('model-viewer');if(viewer.loaded)ready();
rotate.addEventListener('click',()=>{const on=rotate.getAttribute('aria-pressed')!=='true';rotate.setAttribute('aria-pressed',String(on));viewer.autoRotate=on;});
reset.addEventListener('click',()=>{viewer.autoRotate=false;rotate.setAttribute('aria-pressed','false');viewer.cameraOrbit='35deg 65deg 18m';viewer.cameraTarget='0m 3.6m 0m';viewer.fieldOfView='28deg';viewer.jumpCameraToGoal();});
document.addEventListener('visibilitychange',()=>{if(document.hidden){viewer.autoRotate=false;rotate.setAttribute('aria-pressed','false');}});
</script></body></html>'''
html=html.replace('%%MODEL%%',model).replace('%%POSTER%%',poster).replace('%%BUNDLE%%',bundle).replace('%%SIZE%%',str(round(metrics['file_bytes']/1000))).replace('%%TRIANGLES%%',format(metrics['triangles'],',').replace(',',' '))
(OUT/'preview.html').write_text(html)
print('Autonomous preview:',(OUT/'preview.html').stat().st_size,'bytes; original notices:',len(notices))
