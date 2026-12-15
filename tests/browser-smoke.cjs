"use strict";
const {chromium}=require("playwright");
const assert=require("node:assert/strict");
(async()=>{
 const browser=await chromium.launch({headless:true});
 try {
  for(const path of ["/","/offline.html"]){
   const page=await browser.newPage();
   const errors=[];
   page.on("pageerror",e=>errors.push(e.message));
   await page.goto("http://127.0.0.1:8765"+path);
   await page.locator("#lang").selectOption("ru");
   assert.equal(await page.locator('[data-tab="analyzer"]').innerText(),"Анализатор");
   await page.locator('[data-tab="analyzer"]').click();
   await page.locator("#anPaste").fill("AllowedIPs = 8.8.8.0/24, 8.8.8.8/32, 8.8.8.0/24, 1.1.1.1/32");
   await page.locator("#anRead").click();
   await page.locator("#anContent").waitFor({state:"visible"});
   assert.equal(await page.locator("#anBefore").innerText(),"4");
   assert.equal(await page.locator("#anSafe").innerText(),"2");
   assert.equal(await page.locator("#anDuplicates").innerText(),"1");
   assert.equal(await page.locator("#anNested").innerText(),"1");
   assert.equal(await page.locator("#anAfter").innerText(),"2");
   assert.match(await page.locator("#anOutput textarea").first().inputValue(),/8\.8\.8\.0\/24/);
   await page.locator("#lang").selectOption("en");
   assert.equal(await page.locator('[data-tab="analyzer"]').innerText(),"Analyzer");
   await page.locator("#lang").selectOption("ru");
   await page.locator("#anWipe").click();
   assert.equal(await page.locator("#anContent").isVisible(),false);
   assert.deepEqual(errors,[]);
   console.log("Analyzer smoke test passed:",path);
   await page.close();
  }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
