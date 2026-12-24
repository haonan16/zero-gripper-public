"""Render the verified hand geometry and rollouts to silent H.264 videos."""
import argparse,base64,subprocess,threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright

class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args):
        pass

def render(lang, preview, chrome):
    directory=Path(__file__).resolve().parents[1]
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(directory.parents[1])))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=chrome,args=['--no-sandbox','--enable-unsafe-swiftshader','--disable-dev-shm-usage'])
        page=browser.new_page(viewport={'width':1600,'height':900})
        page.on('pageerror',lambda error:print(error,flush=True))
        page.goto(f'http://127.0.0.1:{server.server_port}/slides/2026-12-10/?pause=1')
        page.wait_for_function("typeof window.renderFrame==='function'")
        def frame(t):
            return base64.b64decode(page.evaluate('([t,c])=>window.renderFrame(t,c)',[t,lang=='zh']))
        if preview:
            for t in (2,9,11,13.8,17,20,23,30,41,49,55,61,70,76,81):
                Path(f'/tmp/needle-{lang}-{t}.jpg').write_bytes(frame(t))
        else:
            out=directory/'assets'/'needle'/f'needle-{lang}.mp4'
            fps=24
            ff=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','image2pipe','-framerate',str(fps),
                                 '-c:v','mjpeg','-i','-','-an','-vcodec','libx264','-threads','5','-crf','16',
                                 '-pix_fmt','yuv420p','-movflags','+faststart',str((Path.home()/('.'+out.name)))],stdin=subprocess.PIPE)
            for i in range(82*fps):
                ff.stdin.write(frame(i/fps))
            ff.stdin.close()
            if ff.wait(): raise RuntimeError('ffmpeg failed')
            (Path.home()/('.'+out.name)).replace(out)
        browser.close()
    server.shutdown()

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('lang',choices=['zh','en'])
    ap.add_argument('--chrome')
    ap.add_argument('--preview',action='store_true')
    args=ap.parse_args()
    render(args.lang,args.preview,args.chrome)
