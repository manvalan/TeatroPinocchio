const { chromium } = require('playwright');
(async () => { const b = await chromium.launch(); const p = await b.newPage({viewport:{width:820,height:1000}, deviceScaleFactor:2});
  await p.goto('http://localhost:8093/'); await p.waitForTimeout(1200);
  await p.screenshot({ path: '/tmp/fase3/img/pagina_regia.png', fullPage: true }); await b.close(); })();
