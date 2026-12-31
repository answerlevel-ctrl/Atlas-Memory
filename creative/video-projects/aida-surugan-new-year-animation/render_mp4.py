import asyncio, os, subprocess
from pathlib import Path
from playwright.async_api import async_playwright

async def main():
    out=Path("render/frames"); out.mkdir(parents=True,exist_ok=True)
    async with async_playwright() as p:
        browser=await p.chromium.launch()
        page=await browser.new_page(viewport={"width":1920,"height":1080},device_scale_factor=1)
        await page.goto("file://"+str(Path("creative/video-projects/aida-surugan-new-year-animation/sheep-greeting.html").resolve()))
        await page.wait_for_timeout(500)
        for i in range(360):
            await page.screenshot(path=str(out/f"{i:04d}.png"))
            await page.wait_for_timeout(1000/30)
        await browser.close()
    Path("render").mkdir(exist_ok=True)
    subprocess.run(["ffmpeg","-y","-framerate","30","-i","render/frames/%04d.png","-c:v","libx264","-pix_fmt","yuv420p","-movflags","+faststart","-crf","18","render/aida-sheep-new-year.mp4"],check=True)
    subprocess.run(["ffprobe","-v","error","-show_entries","format=duration,size","-of","default=noprint_wrappers=1","render/aida-sheep-new-year.mp4"],check=True)
if __name__=="__main__": asyncio.run(main())
