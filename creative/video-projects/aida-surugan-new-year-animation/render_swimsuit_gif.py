import asyncio, subprocess
from pathlib import Path
from playwright.async_api import async_playwright

async def main():
    out=Path("render/aida-swimsuit-frames"); out.mkdir(parents=True,exist_ok=True)
    async with async_playwright() as p:
        browser=await p.chromium.launch()
        page=await browser.new_page(viewport={"width":720,"height":720},device_scale_factor=1)
        await page.goto("file://"+str(Path("creative/video-projects/aida-surugan-new-year-animation/aida-swimsuit.html").resolve()))
        await page.wait_for_timeout(300)
        for i in range(48):
            await page.screenshot(path=str(out/f"{i:03d}.png"))
            await page.wait_for_timeout(1000/12)
        await browser.close()
    target=Path("creative/video-projects/aida-surugan-new-year-animation/output/aida-surugan-swimsuit.gif")
    target.parent.mkdir(parents=True,exist_ok=True)
    subprocess.run(["ffmpeg","-y","-framerate","12","-i","render/aida-swimsuit-frames/%03d.png","-vf","fps=12,scale=640:-1:flags=lanczos,split[s0][s1];[s0]palettegen=max_colors=128[p];[s1][p]paletteuse=dither=bayer","-loop","0",str(target)],check=True)
    probe=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration,size","-of","default=noprint_wrappers=1",str(target)],check=True,capture_output=True,text=True)
    print(probe.stdout)
if __name__=="__main__": asyncio.run(main())
