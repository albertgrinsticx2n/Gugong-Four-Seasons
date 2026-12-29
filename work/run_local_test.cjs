/* Only opens our own generated local test fixture in an isolated, headless browser. */
const { chromium } = require('playwright')
const fs = require('fs')
const path = require('path')
const { fileURLToPath } = require('url')
;(async () => {
 const src = process.argv[2]
 if (!src.startsWith('file:///') || path.basename(fileURLToPath(src))!=='test.html') throw Error('Local test fixture required')
 const browser = await chromium.launch({executablePath:process.env.GUGONG_CHROME || undefined,headless:true,args:['--mute-audio','--allow-file-access-from-files','--disable-sync','--disable-extensions','--disable-background-networking','--disable-component-update','--disable-gpu','--autoplay-policy=no-user-gesture-required']})
 try {
  const p=await browser.newPage({viewport:{width:1520,height:1090}})
  p.on('pageerror',err=>process.stderr.write(String(err)+'\n'))
  await p.goto(src,{waitUntil:'load',timeout:22000})
  try{await p.locator('#findings').filter({hasText:/Passed|failure/}).waitFor({state:'attached',timeout:55000})}catch(err){process.stderr.write(String(err)+'\n')}
  process.stdout.write(await p.locator('#findings').innerHTML())
 } finally {await browser.close()}
})().catch(e=>{process.stderr.write(String(e));process.exitCode=1})
