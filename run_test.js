const puppeteer = require('puppeteer-core');

(async () => {
  const browser = await puppeteer.launch({
    executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    headless: true
  });
  const page = await browser.newPage();
  await page.setViewport({ width: 1280, height: 800 });
  
  await page.goto('https://joaoccaldas.github.io/ai/', { waitUntil: 'load' });
  
  // Skip intro
  await page.keyboard.press(' ');
  await new Promise(resolve => setTimeout(resolve, 500));
  
  for (let i = 0; i <= 15; i++) {
    let info = await page.evaluate((idx) => {
      const active = document.querySelector('.slide.active');
      return active ? { index: idx, id: active.id, content: active.textContent.trim().substring(0, 100).replace(/\s+/g, ' ') } : null;
    }, i);
    console.log(`Step ${i}:`, info);
    
    await page.keyboard.press('ArrowRight');
    await new Promise(resolve => setTimeout(resolve, 300));
  }

  await browser.close();
})();
