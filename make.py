"""紹介・サポート・プライバシーのページを作る → site/docs/（日英1枚、?lang=ja|en で切り替え）。直したら site/ で commit・push。"""
import os, io, html
from PIL import Image
from fontTools import subset
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, 'docs'); G = os.path.dirname(H)
ISSUE = 'https://github.com/harypary/boomavalanche/issues'; STORE = ''  # 公開後に App Store の番号

def two(ja, en, tag='span'): return f'<{tag} lang="ja">{ja}</{tag}><{tag} lang="en">{en}</{tag}>'
def ul(xs): return '<ul>' + ''.join(f'<li>{two(*x)}</li>' for x in xs) + '</ul>'
def p(ja, en): return two(ja, en, 'p')
def h2(ja, en): return f'<h2>{two(ja, en)}</h2>'
def link(u, t): return f'<a href="{u}">{t}</a>'

CSS = '''@font-face{font-family:Peak;src:url(peak.woff) format("woff");font-display:swap}
:root{--sky:#16305f;--dusk:#f0a58c;--snow:#f6f9ff;--ink:#1a2a4c;--board:#1c4c9c;--hot:#f36a10;--line:#c5d5ee}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}body{margin:0;background:var(--snow);color:var(--ink);font:17px/1.8 system-ui,"Hiragino Sans","Yu Gothic UI",sans-serif}
html[data-l=ja] [lang=en],html[data-l=en] [lang=ja]{display:none!important}
header{position:relative;background:linear-gradient(#16305f,#5b6fa5 58%,#f0a58c);color:#fff;padding:18px 20px 96px;overflow:hidden}
header svg{position:absolute;left:0;bottom:-1px;width:100%;height:84px}
nav{max-width:860px;margin:auto;display:flex;flex-wrap:wrap;gap:6px 20px;align-items:center}nav a{color:#fff;text-decoration:none;font-weight:700;padding:8px 0;border-bottom:3px solid transparent}nav a[aria-current]{border-color:#ffd24a}
nav button{margin-left:auto;font:inherit;font-weight:700;color:var(--ink);background:#fff;border:0;border-radius:12px;padding:8px 18px;cursor:pointer}
a:focus-visible,button:focus-visible,summary:focus-visible{outline:3px solid #ffd24a;outline-offset:3px}
h1,h2{font-family:Peak,"Hiragino Maru Gothic ProN",sans-serif;line-height:1.35;font-weight:400;text-wrap:balance}
h1{max-width:860px;margin:34px auto 0;font-size:clamp(30px,6vw,50px)}.date{max-width:860px;margin:6px auto 0;opacity:.92}
main{max-width:860px;margin:auto;padding:14px 20px 60px}h2{font-size:25px;margin:46px 0 8px;color:var(--board)}p{margin:10px 0}li{margin:6px 0}ul{padding-left:1.3em}a{color:#1553b8}
.top{max-width:860px;margin:26px auto 0;display:flex;gap:26px;align-items:center}.top h1{margin:0}.top img{width:132px;height:132px;border-radius:30px;box-shadow:0 0 0 4px #fff}.top p{font-size:19px;margin:10px 0 0}
.shots{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin:26px 0}.shots figure{margin:0}.shots img{width:100%;height:auto;border-radius:18px;display:block;border:3px solid var(--board)}figcaption{font-size:15px;margin-top:8px;line-height:1.6}
.wide{overflow-x:auto}table{border-collapse:collapse;width:100%;margin:12px 0;font-size:16px}td,th{text-align:left;vertical-align:top;padding:12px 14px 12px 0;border-bottom:2px solid var(--line)}th{min-width:9.5em}
details{border-bottom:2px solid var(--line);padding:12px 0}summary{font-weight:700;cursor:pointer}footer{text-align:center;padding:26px;background:var(--sky);color:#fff}
@media(max-width:600px){.top{flex-direction:column;align-items:flex-start;gap:16px}.shots{grid-template-columns:repeat(3,74%);overflow-x:auto;padding-bottom:10px}}
'''
RIDGE = '<svg viewBox="0 0 1200 84" preserveAspectRatio="none" aria-hidden="true"><path fill="#f6f9ff" d="M0 84V52L130 22l96 30 150-44 128 50 118-30 140 34 126-46 150 42 82-20 80 22v24z"/></svg>'
JS = '''(function(){var r=document.documentElement,q=new URLSearchParams(location.search).get("lang"),s;try{s=localStorage.getItem("l")}catch(e){}
function set(l){r.dataset.l=r.lang=l;document.title=document.querySelector("title").dataset[l]}
set(q=="ja"||q=="en"?q:s||((navigator.language||"").slice(0,2)=="ja"?"ja":"en"));
addEventListener("DOMContentLoaded",function(){document.querySelector("nav button").onclick=function(){var l=r.dataset.l=="ja"?"en":"ja";set(l);try{localStorage.setItem("l",l)}catch(e){}}})})()'''

def page(name, tj, te, head, body):
    nav = ''.join(f'<a href="{f}"{" aria-current=page" if f == name else ""}>{two(j, e)}</a>' for f, j, e in (('index.html', 'ゲーム', 'Game'), ('support.html', 'サポート', 'Support'), ('privacy.html', 'プライバシー', 'Privacy')))
    s = f'''<!doctype html><html lang="ja" data-l="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title data-ja="{tj}" data-en="{te}">{tj}</title><meta name="description" content="どかんと雪崩スキー場 / BOOM! Avalanche Resort"><link rel="icon" href="icon.png"><link rel="stylesheet" href="snow.css"><script src="lang.js"></script></head>
<body><header><nav>{nav}<button type="button">{two('English', '日本語')}</button></nav>{head}{RIDGE}</header><main>{body}</main><footer>© 2026 harypary</footer></body></html>'''
    open(os.path.join(D, name), 'w', encoding='utf-8', newline='\n').write(s); return s

def shot(n, src, ja, en):
    a = ''
    for l, s in (('ja', src[0]), ('en', src[1])):
        im = Image.open(os.path.join(G, '_test', s)).convert('RGB'); im.thumbnail((540, 1170)); im.save(os.path.join(D, f'{n}_{l}.jpg'), quality=84); a += f'<img lang="{l}" src="{n}_{l}.jpg" width="{im.width}" height="{im.height}" alt="{ja if l == "ja" else en}">'
    return f'<figure>{a}<figcaption>{two(ja, en)}</figcaption></figure>'

def index(shots):
    head = f'<div class="top"><img src="icon.png" alt="" width="132" height="132"><div><h1>{two("どかんと雪崩スキー場", "BOOM! Avalanche Resort")}</h1>{p("開園は朝8時。それまでに危ない雪を全部落とせ。", "Opening at 8. Bring down the danger snow before then.")}</div></div>'
    b = '<div class="shots">' + ''.join(shots) + '</div>'
    b += h2('爆薬で雪崩を起こして、スキー場を守る', 'Set off avalanches to keep your resort safe')
    b += p('夜のうちに積もった危ない雪に爆薬を置いて、朝のうちに落とします。下から少しずつ落とせば安全。上から1発なら安いけれど、大きな雪崩が建物まで届くかもしれません。流れに爆薬を当てれば、途中で止められます。', 'Overnight snow leaves danger zones on the slopes. Place charges and bring them down before opening. Working up from the bottom is safe. One shot from the top is cheap, but the slide may reach your buildings. Hit the flow with another charge to stop it.')
    b += p('開けたコースの数だけお客さんが来ます。もうけで建物を広げ、世界一のスキー場を目指しましょう。', 'The more runs you open, the more guests arrive. Spend the profit on lifts, lodges and spas, and aim for the best resort in the world.')
    b += p('iPhone・iPad 用。日本語と英語に対応。基本プレイ無料で、広告とアプリ内課金があります。', 'For iPhone and iPad, in English and Japanese. Free to play, with ads and in-app purchases.')
    b += (f'<p><a href="https://apps.apple.com/app/id{STORE}">App Store</a></p>' if STORE else p('App Store での公開を準備しています。', 'Coming to the App Store.'))
    page('index.html', 'どかんと雪崩スキー場', 'BOOM! Avalanche Resort', head, b)

def support():
    Q = [(('雪崩が建物まで届いてしまいます', 'Avalanches keep reaching my buildings'), ('下の赤い雪から順に、小さく落としてください。流れている雪に爆薬を当てると止められます。夕方に「防護壁」を建てるのも効きます。' , 'Clear the red snow from the bottom up, in small slides. You can also stop a moving slide by hitting it with a charge. Building a Barrier in the evening helps too.')),
         (('コインが無くなりました', 'I ran out of coins'), ('爆薬だけは、足りなくても借りて買えます。毎朝の無料の爆薬もあります。', 'You can still buy charges on credit, and you get free charges every morning.')),
         (('遊び方をもう一度見たい', 'How do I see the instructions again?'), ('一時停止のボタンから「遊び方」を開いてください。', 'Tap the pause button, then open How to play.')),
         (('買った物が使えません。機種を変えました', 'My purchase is missing, or I have a new device'), ('買った時と同じ Apple Account で「お店」か「設定」を開き、「買った物を戻す」を押してください。戻るのは「広告を消す」と「はじめてセット」の爆薬+1です。コインは戻せません。', 'Sign in with the Apple Account you bought it with, open Shop or Settings and tap Restore. This brings back Remove Ads and the extra morning charge from the Starter Set. Coins cannot be restored.')),
         (('返金してほしい', 'I would like a refund'), ('支払いと返金は Apple が受け付けています。' + link('https://reportaproblem.apple.com/', 'reportaproblem.apple.com') + ' から申し込んでください。', 'Apple handles payments and refunds. Please ask at ' + link('https://reportaproblem.apple.com/', 'reportaproblem.apple.com') + '.')),
         (('広告を見たのに、ごほうびがもらえません', 'I watched an ad but got no reward'), ('途中で閉じると、もらえません。広告を読み込めない時は、電波のよい所で少し待ってからもう一度押してください。', 'Closing an ad early gives no reward. If an ad cannot load, wait a little and try again with a good connection.')),
         (('遊んだ記録を送るのをやめたい', 'How do I stop sending play records?'), ('「設定」の「遊んだ記録を送る」を押して、オフにしてください。', 'Open Settings and tap Play records so that it says OFF.')),
         (('アプリを消すと、進みはどうなりますか', 'What happens to my progress if I delete the app?'), ('進みは端末の中だけにあるので、いっしょに消えます。', 'Progress is kept only on your device, so it is deleted too.'))]
    b = ''.join(f'<details><summary>{two(*q)}</summary>{p(*a)}</details>' for q, a in Q)
    b += h2('問い合わせ', 'Contact') + p(link(ISSUE, 'GitHub の問い合わせページ') + ' に書いてください（GitHub への無料登録が必要です）。だれでも読める場所なので、名前や連絡先、購入の番号は書かないでください。機種と iOS の版、何をした時に起きたかがあると助かります。', 'Please write on our ' + link(ISSUE, 'GitHub issues page') + ' (a free GitHub account is needed). Anyone can read it, so please leave out your name, contact details and order numbers. Your device model, iOS version and what you were doing all help.')
    page('support.html', 'サポート | どかんと雪崩スキー場', 'Support | BOOM! Avalanche Resort', f'<h1>{two("サポート", "Support")}</h1>', b)

def privacy():
    b = p('iPhone・iPad 用ゲーム「どかんと雪崩スキー場」（作者 harypary）が扱う情報の説明です。会員登録はなく、名前、メールアドレス、電話番号を聞くことはありません。作者は、情報を集めるための自分のサーバーを持っていません。', 'This page explains what information the iPhone and iPad game BOOM! Avalanche Resort (by harypary) handles. There is no account, and the game never asks for your name, email address or phone number. The developer has no server of their own for collecting data.')
    T = [(('Google（広告）', 'Google (ads)'), ('広告を準備する時と出す時。', 'When ads are loaded and shown.')), (('Unity（遊んだ記録）', 'Unity (play records)'), ('「送る」と答えた人だけ。いつでもやめられます。', 'Only if you choose Allow. You can stop at any time.')), (('Unity（購入）', 'Unity (purchases)'), ('商品を買おうとした時など。記録を「送らない」と答えた人も対象です。', 'When you try to buy something, for example, even if you chose Don’t allow for play records.')), (('Unity（機種の統計）', 'Unity (device statistics)'), ('ゲームを起動した時など。', 'When the game starts, for example.')), (('Apple', 'Apple'), ('購入した時。', 'When you make a purchase.'))]
    b += h2('情報が送られる先', 'Who receives information') + '<div class="wide"><table>' + ''.join(f'<tr><th>{two(*a)}</th><td>{two(*c)}</td></tr>' for a, c in T) + '</table></div>'
    b += h2('端末の中に置く物', 'Kept on your device') + p('ゲームの進み、コイン、設定、買った物、質問への答えは、端末の中に保存します。アプリを消すと消えます。端末のバックアップには残ることがあります。', 'Your progress, coins, settings, purchases and answers are saved on your device. They are deleted with the app, though a device backup may still contain them.')
    b += h2('広告（Google AdMob）', 'Ads (Google AdMob)') + p('自分で選んで見る「ごほうび広告」と、夜になる時に時々出る全画面の広告があります。広告の表示、効果の確認、不正の防止、不具合の調査のために、Google が次の情報を集めます。', 'The game has rewarded ads that you choose to watch, and an occasional full-screen ad when night falls. Google collects the following to show ads, measure them, prevent fraud and diagnose problems.')
    b += ul([('IP アドレスと、そこから分かるおおよその場所', 'Your IP address, and the approximate location it suggests'), ('端末やアプリを見分ける番号。広告用の番号（IDFA）は、追跡を許可した時だけ', 'Identifiers for your device or app. The advertising identifier (IDFA) is used only if you allow tracking'), ('見た広告、広告を押したこと、アプリの起動などの操作', 'Actions such as ads you saw or tapped, and app launches'), ('不具合の記録と、起動にかかった時間などの動作の記録', 'Crash logs, and performance data such as launch time')])
    b += p('追跡（トラッキング）の許可は、iOS の画面で聞きます。断っても、ゲームは全部遊べます。あとから iOS の「設定」→「プライバシーとセキュリティ」→「トラッキング」で変えられます。', 'iOS asks whether you allow tracking. The whole game works either way. You can change this later in iOS Settings, under Privacy &amp; Security, then Tracking.')
    b += p('ヨーロッパなど、法律で必要な地域では、広告を準備する前に同意の画面を出します。答えは、ゲームの「設定」→「プライバシー設定」で変えられます。このボタンは、必要な地域だけに出ます。', 'Where the law requires it, such as in Europe, a consent form appears before any ads are loaded. You can change your answer in the game under Settings, then Privacy choices. That button appears only in those regions.')
    b += p('「広告を消す」を買うと広告は出なくなり、次にアプリを起動した時から、広告の準備もしません。', 'After you buy Remove Ads, no more ads are shown, and from the next launch the game no longer prepares ads.')
    b += p('くわしくは ' + link('https://policies.google.com/technologies/partner-sites?hl=ja', 'Google による情報の使い方') + ' と ' + link('https://policies.google.com/privacy?hl=ja', 'Google のプライバシーポリシー') + ' をご覧ください。', 'See ' + link('https://policies.google.com/technologies/partner-sites?hl=en', 'how Google uses information') + ' and the ' + link('https://policies.google.com/privacy?hl=en', 'Google Privacy Policy') + '.')
    b += h2('遊んだ記録（Unity Analytics）', 'Play records (Unity Analytics)') + p('初めて起動した時に、送ってもよいかを聞きます。「送る」と答えるまで送りません。「送る」と答えた人からは、次の情報を Unity に送ります。', 'The game asks for permission the first time you open it, and sends nothing until you choose Allow. If you allow it, the following goes to Unity.')
    b += ul([('何日目か、使った爆薬、開けたコース、お客さんの数、もうけ、コイン、天気、建物', 'Game day, charges used, runs opened, guests, profit, coins, weather and buildings'), ('「今日の山」の結果、練習の進み、開いた画面、変えた設定', 'Daily Peak results, lesson progress, screens opened and settings changed'), ('ごほうび広告とお店のボタンを押したこと、その結果、買った商品と値段', 'Taps on rewarded ad and shop buttons, what happened next, and the item and price if you buy'), ('機種、OS、画面、言語、アプリの版、起動と終了などの基本の情報', 'Basic details such as device model, OS, screen, language, app version, and when the app starts and ends'), ('IP アドレスから分かる国', 'Your country, based on your IP address'), ('Unity がアプリごとに作る番号と、端末を見分ける番号（IDFV）', 'An identifier Unity creates for the app, and the identifier for vendor (IDFV)')])
    b += p('どこでつまずくかを調べて、ゲームを直すために使います。広告を選ぶためには使いません。', 'We use it to find where players get stuck and to improve the game, not to choose ads.')
    b += p('やめる時は、ゲームの「設定」で「遊んだ記録を送る」をオフにしてください。送るのを止め、送った記録を消すように Unity に頼みます。', 'To stop, open Settings in the game and switch Play records to OFF. The game stops sending and asks Unity to delete what was already sent.')
    b += h2('購入', 'Purchases') + p('支払いは Apple が扱います。カードの番号などが作者に届くことはありません。', 'Apple handles payment. The developer never receives your card details.') + p('購入には Unity の部品を使っています。この部品は、遊んだ記録をオフにしていても、商品を買おうとした時（途中でやめた時や失敗した時も）などに、次の情報を Unity に送ります。', 'Purchases use a software component made by Unity. When you try to buy something, including when you cancel or the purchase fails, it sends the following to Unity even if Play records is OFF.')
    b += ul([('商品、値段、通貨、結果', 'The product, price, currency and result'), ('購入の番号と、Apple のレシート', 'The transaction number and Apple receipt'), ('端末を見分ける番号（IDFV）と、Unity が作る番号', 'The IDFV and identifiers created by Unity'), ('機種、OS、言語、保存容量、端末を起動した時刻', 'Device model, OS, language, storage size and the time the device was started'), ('アプリの版と、アプリを入れた日時', 'The app version and when the app was installed')]) + p('これを止める設定はありません。', 'There is no setting to turn this off.')
    b += h2('機種の統計（Unity）', 'Device statistics (Unity)') + p('ゲームを動かす Unity の部品は、起動した時などに、機種、OS、画面、メモリなどの統計を Unity に送ることがあります。', 'The Unity engine that runs the game may send Unity statistics such as device model, OS, screen and memory, for example when the game starts.')
    b += p('Unity での情報の扱いと、見せてもらう・消してもらう方法は、' + link('https://unity.com/legal/game-player-and-app-user-privacy-policy', 'Unity のプライバシーポリシー（英語）') + ' にあります。Apple については ' + link('https://www.apple.com/legal/privacy/', 'Apple のプライバシーポリシー') + ' をご覧ください。', 'The ' + link('https://unity.com/legal/game-player-and-app-user-privacy-policy', 'Unity privacy policy') + ' explains how Unity handles information and how to ask to see or delete it. For Apple, see the ' + link('https://www.apple.com/legal/privacy/', 'Apple Privacy Policy') + '.')
    b += h2('子どもの利用', 'Children') + p('13歳未満の子どもに向けたゲームではありません。13歳未満と分かっている人の情報を、わざと集めることはありません。', 'This game is not directed at children under 13, and we do not knowingly collect information from them.')
    b += h2('変更と問い合わせ', 'Changes and contact') + p('内容を変えた時は、このページと日付を直します。質問は ' + link(ISSUE, 'GitHub の問い合わせページ') + ' へどうぞ。だれでも読める場所なので、個人の情報は書かないでください。', 'If this policy changes, we will update this page and its date. For questions, use our ' + link(ISSUE, 'GitHub issues page') + '. Anyone can read it, so please leave out personal information.')
    page('privacy.html', 'プライバシーポリシー | どかんと雪崩スキー場', 'Privacy Policy | BOOM! Avalanche Resort', f'<h1>{two("プライバシーポリシー", "Privacy Policy")}</h1><p class="date">{two("2026年12月31日から有効", "Effective December 31, 2026")}</p>', b)

if __name__ == '__main__':
    os.makedirs(D, exist_ok=True); Image.open(os.path.join(G, 'unity/Assets/Icon/icon.png')).convert('RGB').resize((512, 512), Image.LANCZOS).save(os.path.join(D, 'icon.png'))
    open(os.path.join(D, 'snow.css'), 'w', encoding='utf-8', newline='\n').write(CSS); open(os.path.join(D, 'lang.js'), 'w', encoding='utf-8', newline='\n').write(JS)
    import shots_list
    index([shot(*s) for s in shots_list.LIST]); support(); privacy()
    import re
    t = ''.join(''.join(re.findall(r'<h[12]>.*?</h[12]>', open(os.path.join(D, f), encoding='utf-8').read(), re.S)) for f in ('index.html', 'support.html', 'privacy.html'))
    o = subset.Options(); o.flavor = "woff"; f = subset.load_font(os.path.join(G, 'unity/Assets/Resources/Type/MochiyPopOne-Regular.ttf'), o); s = subset.Subsetter(o); s.populate(text=''.join(sorted(set(html.unescape(t)))) + 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'); s.subset(f); subset.save_font(f, os.path.join(D, 'peak.woff'), o)
