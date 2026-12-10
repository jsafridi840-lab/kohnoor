# Guide-page helpers shared by build.py and the one-off patch of the deployed
# pages (2026-12-08, Pinterest agent audit):
#  * og_type(path): guide pages declare og:type "article" so Pinterest Rich Pins
#    (article type) switch on; utility pages stay "website".
#  * signup_html(...): the email signup block for place guides (BUILD-PLAN §6E —
#    an owned list, so a Pinterest distribution drop never means zero).
from html import escape as e

# Pages that are tools, forms or site furniture, not guides.
NOT_ARTICLE = {"/", "/ur/", "/admin/", "/contact/", "/ur/contact/", "/privacy/", "/ur/privacy/", "/about/",
               "/list-your-business/", "/ur/list-your-business/", "/plan/", "/map/", "/ur/map/", "/gallery/",
               "/offline/", "/404.html", "/press/", "/pins/", "/regions/", "/ur/regions/", "/interests/",
               "/ur/interests/", "/itineraries/"}

def og_type(path):
    return "website" if path in NOT_ARTICLE else "article"

SIGNUP_STYLE = ("<style>.kn-signup{background:#0E2433;color:#fff;padding:36px 0;margin-top:8px}"
                ".kn-signup .box{max-width:720px;margin:0 auto;padding:0 20px}"
                ".kn-signup h2{margin:0 0 6px;font-size:24px;color:#fff}"
                ".kn-signup p{margin:0 0 14px;color:#d8e1e8}"
                ".kn-signup form{display:flex;gap:10px;flex-wrap:wrap}"
                ".kn-signup input[type=email]{flex:1 1 240px;font:inherit;font-size:16px;padding:12px 14px;border-radius:12px;border:1px solid #2c4a5e;background:#fff;color:#0E2433}"
                ".kn-signup .hp{position:absolute;width:1px;height:1px;opacity:0;overflow:hidden;clip-path:inset(50%);pointer-events:none}"
                ".kn-signup .fine{font-size:13px;margin:10px 0 0;color:#a9bac6}.kn-signup .fine a{color:#F0B866}"
                ".kn-signup .msg{margin:10px 0 0;font-weight:700;color:#F0B866}</style>")

SIGNUP_JS = ("<script>document.querySelectorAll('.kn-signup form').forEach(function(f){f.addEventListener('submit',function(ev){"
             "ev.preventDefault();var m=f.parentNode.querySelector('.msg'),b=f.querySelector('button');b.disabled=true;"
             "fetch('/api/subscribe',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify(Object.fromEntries(new FormData(f)))})"
             ".then(function(r){return r.json()}).then(function(j){m.textContent=j.ok?f.dataset.ok:(j.error||f.dataset.err);if(j.ok)f.reset()})"
             ".catch(function(){m.textContent=f.dataset.err}).finally(function(){b.disabled=false})})})</script>")

def signup_html(pid, name, lang="en"):
    if lang == "ur":
        h, p, btn, ok, err = ("سڑک اور موسم کی تازہ خبریں ای میل پر",
                              f"جب بابوسر، خنجراب اور دیوسائی کے راستے کھلیں اور جب {name} جانے کا بہترین وقت ہو، ایک مختصر ای میل۔ مفت، کوئی اسپام نہیں، جب چاہیں بند کریں۔",
                              "خبریں حاصل کریں", "شکریہ! آپ کا نام فہرست میں شامل ہو گیا۔", "معذرت، ابھی محفوظ نہیں ہو سکا۔ بعد میں کوشش کریں۔")
        fine = 'آپ کا ای میل صرف انہی خبروں کے لیے استعمال ہوگا۔ <a href="/ur/privacy/">رازداری</a>'
        ph = "آپ کا ای میل"
    else:
        h, p, btn, ok, err = ("Road & season updates by email",
                              f"One short email when the Babusar, Khunjerab and Deosai roads open, and when {e(name)} is at its best. Free, no spam, unsubscribe any time.",
                              "Get updates", "Thanks! You're on the list.", "Sorry, that didn't save. Please try again later.")
        fine = 'We use your email only for these updates. <a href="/privacy/">Privacy</a>'
        ph = "you@example.com"
    return (f'<section class="kn-signup" id="updates" aria-labelledby="su-h-{e(pid)}">{SIGNUP_STYLE}<div class="box">'
            f'<h2 id="su-h-{e(pid)}">{h}</h2><p>{p}</p>'
            f'<form action="/api/subscribe" method="post" data-ok="{e(ok)}" data-err="{e(err)}">'
            f'<input type="hidden" name="place" value="{e(pid)}"><input type="hidden" name="lang" value="{lang}">'
            f'<label class="sr" for="su-email-{e(pid)}">Email</label>'
            f'<input id="su-email-{e(pid)}" type="email" name="email" required placeholder="{e(ph)}" autocomplete="email" maxlength="200">'
            f'<input type="text" name="website" class="hp" tabindex="-1" autocomplete="off" aria-hidden="true">'
            f'<button class="btn" type="submit">{btn}</button></form>'
            f'<p class="fine">{fine}</p><p class="msg" role="status"></p></div>{SIGNUP_JS}</section>')

PRIVACY_EN = ('<h2>Email updates</h2>\n<p>If you sign up for road and season updates, we store your email address, the guide you signed up from, '
              'your language and the date in our database at Cloudflare. We use it only to send those updates; we never sell or share it. '
              'Every update email has an unsubscribe link, and you can also ask us to delete your address at any time.</p>\n')
PRIVACY_UR = ('<h2>ای میل اپڈیٹس</h2>\n<p>اگر آپ سڑک اور موسم کی خبروں کے لیے سائن اپ کریں تو ہم آپ کا ای میل، وہ صفحہ جہاں سے سائن اپ کیا، زبان اور تاریخ Cloudflare پر اپنے ڈیٹا بیس میں رکھتے ہیں۔ '
              'یہ صرف انہی خبروں کے لیے استعمال ہوتا ہے، کبھی بیچا یا شیئر نہیں کیا جاتا۔ ہر ای میل میں ان سبسکرائب کا لنک ہوتا ہے، اور آپ کسی بھی وقت اپنا ای میل ہٹانے کا کہہ سکتے ہیں۔</p>\n')
