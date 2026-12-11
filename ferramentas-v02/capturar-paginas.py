#!/usr/bin/python3
"""Capturas das páginas do agenteosd (QA rápido no host). Uso: capturar-paginas.py <saida> pagina1 pagina2 ..."""
import sys, asyncio
from playwright.async_api import async_playwright
async def main(saida, paginas):
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        pg = await b.new_page(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
        for nome in paginas:
            rota, _, extra = nome.partition(":")
            await pg.goto(f"http://127.0.0.1:7700/#/{rota}"); await pg.wait_for_timeout(2500)
            if extra:
                for passo in extra.split(","):
                    await pg.click(f"text={passo}"); await pg.wait_for_timeout(1200)
            await pg.screenshot(path=f"{saida}/{nome.replace(':','_').replace(',','_')}.png"); print("ok", nome)
        await b.close()
asyncio.run(main(sys.argv[1], sys.argv[2:]))
