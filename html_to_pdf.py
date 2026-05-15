"""
KPMG 簡報 → PDF（Playwright 向量列印）
用法: py html_to_pdf.py [input.html] [output.pdf]
不帶參數 = 自動找最新 KPMG_提案_*.html
也可將 HTML 拖到「轉PDF.bat」一鍵轉換
"""
import sys, os, glob
from pathlib import Path

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    print("pip install playwright && py -m playwright install chromium"); sys.exit(1)

W, H = 1200, 675

def convert(html_path, out_path=None):
    html_path = os.path.abspath(html_path)
    if out_path is None:
        out_path = os.path.splitext(html_path)[0] + '.pdf'

    print(f"Input:  {os.path.basename(html_path)}")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={'width': W, 'height': H})
        page.goto(Path(html_path).as_uri(), wait_until='networkidle')
        page.wait_for_timeout(1500)

        # Prepare all slides for printing
        page.evaluate("""() => {
            // Handle slideshow export (has .slide-page wrappers)
            const pages = document.querySelectorAll('.slide-page');
            if (pages.length > 0) {
                pages.forEach(sp => {
                    sp.style.display = 'block';
                    sp.style.width = '1200px';
                    sp.style.height = '675px';
                    sp.style.pageBreakAfter = 'always';
                });
            }
            // Handle raw template files (no .slide-page, direct .slide)
            document.querySelectorAll('.slide').forEach(s => {
                s.style.margin = '0';
                s.style.boxShadow = 'none';
                s.style.borderRadius = '0';
                s.style.width = '1200px';
                s.style.height = '675px';
                s.style.overflow = 'hidden';
                s.style.pageBreakAfter = 'always';
            });
            // Hide nav & edit UI
            const nav = document.querySelector('.slide-nav');
            if (nav) nav.style.display = 'none';
            const hint = document.querySelector('.edit-hint');
            if (hint) hint.style.display = 'none';
            // Remove contenteditable outlines
            document.querySelectorAll('[contenteditable]').forEach(el => {
                el.removeAttribute('contenteditable');
            });
            document.body.style.margin = '0';
            document.body.style.padding = '0';
            document.body.style.overflow = 'visible';
            document.body.style.background = '#fff';
        }""")
        page.wait_for_timeout(500)

        n = page.eval_on_selector_all('.slide', 'els => els.length')

        page.pdf(
            path=out_path,
            width='1200px',
            height='675px',
            print_background=True,
            margin={'top': '0', 'right': '0', 'bottom': '0', 'left': '0'},
            prefer_css_page_size=False
        )
        browser.close()

    size_mb = os.path.getsize(out_path) / 1024 / 1024
    print(f"Output: {out_path}")
    print(f"  {n} pages, {size_mb:.1f} MB")

def main():
    sd = os.path.dirname(os.path.abspath(__file__))
    if len(sys.argv) >= 2:
        out = sys.argv[2] if len(sys.argv) >= 3 else None
        convert(os.path.abspath(sys.argv[1]), out)
    else:
        found = glob.glob(os.path.join(sd, "KPMG_提案_*.html"))
        if found:
            f = max(found, key=os.path.getmtime)
            print(f"Auto: {os.path.basename(f)}")
            convert(f)
        else:
            files = sorted(glob.glob(os.path.join(sd, "W*.html")))
            if not files:
                print("No HTML found"); sys.exit(1)
            for f in files:
                convert(f)
                print()

if __name__ == '__main__':
    main()
