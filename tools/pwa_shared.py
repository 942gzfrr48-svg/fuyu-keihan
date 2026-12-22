"""Phone-app additions shared by the Claude artifact and the GitHub Pages copy.
Idempotent: safe to run on a freshly fetched index.html."""
import sys

MARK = '<!-- pwa:v1 -->'

HEAD = '''<!-- pwa:v1 -->
<link rel="manifest" href="manifest.webmanifest">
<meta name="theme-color" content="#25306b">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta property="og:title" content="冬日京阪 · Kyoto &amp; Osaka">
<meta property="og:description" content="Our 9-day winter trip: Kyoto, Osaka and Kobe, 25 Dec 2026 – 2 Jan 2027">
<meta property="og:image" content="share.jpg">
<meta property="og:type" content="website">'''

CSS = '''
/* ---- Install hint (phone app) ---- */
.ihint{position:fixed;left:12px;right:12px;bottom:calc(84px + env(safe-area-inset-bottom,0px));z-index:55;display:flex;align-items:center;gap:12px;padding:12px 12px 12px 14px;border-radius:18px;background:var(--ind);color:#fff;box-shadow:0 10px 30px rgba(20,24,60,.35);max-width:560px;margin:0 auto}
.ihint[hidden]{display:none}
.ihint img{width:44px;height:44px;border-radius:11px;flex:none}
.ihint p{margin:0;font-size:15px;line-height:1.35;flex:1}.ihint b{display:block;font-size:16px}
.ihint button{font:inherit;font-weight:800;border:0;border-radius:12px;min-height:44px;padding:0 14px;cursor:pointer}
.ihint .go{background:#fff;color:var(--ind)}.ihint .x{background:transparent;color:#fff;min-width:44px;padding:0;font-size:20px}
'''

HTML = '''<div class="ihint" id="ihint" role="dialog" aria-label="Install the app" hidden><img src="icon-192.png" alt=""><p id="ihtext"></p><button type="button" class="go" id="ihgo" hidden>Install</button><button type="button" class="x" id="ihx" aria-label="Dismiss">×</button></div>
'''

JS = '''<script>
/* pwa:v1 - offline cache and install hint; does nothing inside Claude */
(function(){
 var framed=false;try{framed=window.self!==window.top}catch(e){framed=true}
 if(framed)return;
 if('serviceWorker' in navigator&&location.protocol!=='file:'){window.addEventListener('load',function(){navigator.serviceWorker.register('sw.js').catch(function(){})})}
 var standalone=(window.matchMedia&&matchMedia('(display-mode: standalone)').matches)||navigator.standalone===true;
 var hide=false;try{hide=localStorage.getItem('kx-install-hide')==='1'}catch(e){}
 if(standalone||hide)return;
 var box=document.getElementById('ihint'),txt=document.getElementById('ihtext'),go=document.getElementById('ihgo'),x=document.getElementById('ihx');
 if(!box)return;
 var ios=/iphone|ipad|ipod/i.test(navigator.userAgent)||(navigator.platform==='MacIntel'&&navigator.maxTouchPoints>1);
 var deferred=null;
 function show(){box.hidden=false}
 function done(){box.hidden=true;try{localStorage.setItem('kx-install-hide','1')}catch(e){}}
 x.addEventListener('click',done);
 if(ios){txt.innerHTML='<b>Add to Home Screen</b>In Safari, tap Share, then “Add to Home Screen”. Works offline.';setTimeout(show,1500)}
 window.addEventListener('beforeinstallprompt',function(e){e.preventDefault();deferred=e;txt.innerHTML='<b>Install 冬日京阪</b>Opens full screen and works offline.';go.hidden=false;show()});
 go.addEventListener('click',function(){if(!deferred)return;deferred.prompt();deferred.userChoice.finally(function(){deferred=null;done()})});
 window.addEventListener('appinstalled',done);
})();
</script>
'''

OLD_VCH_CONF = '<h3>${esc(v.name)}</h3><div class="vconf"><span>Confirmation no.</span><b>${esc(v.conf)}</b><small>Booking no. ${esc(v.bk)}</small></div>'
NEW_VCH_CONF = '<h3>${esc(v.name)}</h3>${v.conf?`<div class="vconf"><span>Confirmation no.</span><b>${esc(v.conf)}</b><small>Booking no. ${esc(v.bk)}</small></div>`:`<p class="vft">Booking numbers and the voucher image are kept out of this public copy. Open them in the Claude version of the app, or in your booking email.</p>`}'
OLD_VCH_IMG = '<a href="${v.img}" target="_blank" rel="noopener"><img src="${v.img}" alt="Check-in voucher for ${esc(v.name)}" class="vimg"></a>'
NEW_VCH_IMG = '${v.img?`<a href="${v.img}" target="_blank" rel="noopener"><img src="${v.img}" alt="Check-in voucher for ${esc(v.name)}" class="vimg"></a>`:\'\'}'
OLD_GUEST = '<dt>Guest</dt><dd>${esc(v.guest)}</dd><dt>Payment</dt><dd>${esc(v.pay)}</dd>'
NEW_GUEST = '${v.guest?`<dt>Guest</dt><dd>${esc(v.guest)}</dd>`:\'\'}${v.pay?`<dt>Payment</dt><dd>${esc(v.pay)}</dd>`:\'\'}'


def patch(s):
    if MARK in s:
        return s
    s = s.replace('<link rel="manifest" href="manifest.json">\n', '', 1)
    s = s.replace('<meta name="apple-mobile-web-app-title"', HEAD + '\n<meta name="apple-mobile-web-app-title"', 1)
    s = s.replace('</style>', CSS + '</style>', 1)
    i = s.index('<nav class="bot"')
    s = s[:i] + HTML + s[i:]
    for a, b in ((OLD_VCH_CONF, NEW_VCH_CONF), (OLD_VCH_IMG, NEW_VCH_IMG), (OLD_GUEST, NEW_GUEST)):
        assert a in s, a[:60]
        s = s.replace(a, b, 1)
    k = s.rindex('</body>')
    s = s[:k] + JS + s[k:]
    return s


if __name__ == '__main__':
    p = sys.argv[1]
    s = open(p, encoding='utf-8').read()
    open(p, 'w', encoding='utf-8').write(patch(s))
    print('patched' if MARK in s or True else '')
