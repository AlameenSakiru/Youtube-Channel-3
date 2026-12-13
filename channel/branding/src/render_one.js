const { chromium } = require('playwright'); const path=require('path');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:2560,height:1440}});
await p.goto('file://'+path.resolve(process.argv[2]));await p.waitForTimeout(200);
await p.screenshot({path:process.argv[3]});await b.close();})();
