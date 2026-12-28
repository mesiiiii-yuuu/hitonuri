import re,json,shutil,os,urllib.parse as U
from bs4 import BeautifulSoup as B
from PIL import Image
ROOT=os.path.dirname(os.path.abspath(__file__))+'/';SRC=ROOT;OUT=ROOT+'../public/';SITE='https://hitonuri.com';DAY='2026-12-28'
shutil.rmtree(OUT,ignore_errors=True);shutil.copytree(SRC+'img',OUT+'img')
s=B(open(SRC+'template.html').read(),'html.parser')
P={'home':('','ひとぬり｜質感で選ぶコスメガイド','リップやファンデーションを、ツヤ・マット・シアー・ラメの質感から選ぶコスメガイド。予算と仕上がりから通販の検索結果も開けます。','hero'),
'lip':('lip','リップの選び方｜見るのは色持ち・荒れやすさ・塗り直し','リップを選ぶ前に見たい3点と、質感別の違いを紹介。食事のある日、乾燥する日、薄いメイクの日に合うタイプが分かります。','lip'),
'base':('base','ベースメイクの選び方｜くずれ方と色の合わせ方','ファンデーション選びで見たい、くずれ方のタイプ、首との色の差、日中の過ごし方の3点をまとめました。','base'),
'eye':('eye','アイシャドウパレットの選び方｜中間色・ラメ・締め色','アイシャドウパレットを選ぶときに見る3点。中間色の好み、ラメの大きさ、締め色の濃さから、出番の多いパレットを選べます。','eye'),
'skin':('skin','スキンケアの選び方｜続けられる値段と肌に合うか','スキンケアを増やす前に見たい3点。1か月あたりの値段、一度に一つだけ替えること、肌に合わないときの対処をまとめました。','skin'),
'a-texture':('lip-texture','ツヤ・マット・シアー・ティントの違い｜リップの質感を比較','リップの質感4タイプを、ツヤ感、落ちにくさ、うるおいで比較。同じ赤でも印象が変わる理由と、落ちにくい塗り方も紹介します。','t_gloss','lip'),
'a-first':('first-depacos','はじめてのデパコスはリップから｜予算とカウンターでの頼み方','デパコスが初めてなら最初の一品はリップがおすすめ。予算の決め方、カウンターでの伝え方、買わずに帰るときの言い方まで。','t_matte','lip'),
'a-cushion':('cushion-foundation','クッションファンデの選び方｜21・23の意味とSPFの見方','クッションファンデを仕上がり、色、SPFの順に絞る方法。21や23などの色番号の見方と、くずれにくいつけ方も分かります。','base','base'),
'a-eye':('eyeshadow-4colors','4色アイシャドウの塗り方｜どの色をどこに、どの順番で','4色アイシャドウパレットの塗る順番と場所を4手で解説。まぶたが腫れて見えるときや、粉が落ちるときの直し方も紹介します。','eye','eye'),
'a-order':('skincare-order','スキンケアの順番｜朝と夜で違うところ','化粧水、美容液、乳液、日焼け止めの順番を朝と夜に分けて整理。面倒な日に減らすならどれを残すかも紹介します。','skin','skin'),
'a-gift':('cosmetics-gift','コスメのプレゼントで失敗しない選び方｜好みを知らない相手にも','好みや肌質が分からない相手に贈りやすいコスメと、避けたいもの。渡す前に見ておきたい点もまとめました。','t_shimmer','skin'),
'about':('about','このサイトについて｜広告とプライバシー','ひとぬりの広告の扱い、記事の書き方、画像、プライバシーについての説明です。','hero')}
url=lambda k:'/'+P[k][0]+('/' if P[k][0] else '')
# 動画で紹介したコスメ：picks.json が空なら、ページもリンクも作らない
PICKS=json.load(open(ROOT+'picks.json'))
if PICKS:
    e=lambda t:str(t).replace('&','&amp;').replace('<','&lt;').replace('>','&gt;').replace('"','&quot;')
    P['picks']=('picks','動画で紹介したコスメ｜使った感想と買える場所','TikTokとInstagramの動画で紹介したコスメの一覧です。よかった点と気になった点、買える場所をまとめています。','hero')
    def card(x):
        kw=x['brand']+' '+x['name']
        img=f'<img src="img/{e(x["photo"])}" alt="{e(kw)}の写真" loading="lazy">' if x.get('photo') else ''
        pr=f'<p class="note">購入時の価格 {e(x["price"])}（{e(x["checked"])}時点）</p>' if x.get('price') else ''
        ra=e(x.get('rakuten') or 'https://search.rakuten.co.jp/search/mall/'+U.quote(kw)+'/100939/');az=e(x.get('amazon') or 'https://www.amazon.co.jp/s?k='+U.quote(kw))
        return f'<article class="pick shop0" id="{e(x["id"])}">{img}<div><p class="note">{e(x["brand"])}</p><h2>{e(x["name"])}</h2>{pr}<dl><dt>よかった点</dt><dd>{e(x["good"])}</dd><dt>気になった点</dt><dd>{e(x["bad"])}</dd><dt>向いている人</dt><dd>{e(x["for"])}</dd></dl><div class="go"><a class="btn" target="_blank" rel="sponsored noopener" href="{ra}">楽天市場で見る</a><a class="btn alt" target="_blank" rel="sponsored noopener" href="{az}">Amazonで見る</a></div></div></article>'
    s.select_one('#v-about').insert_before(B('<main id="v-picks" class="view art" hidden><div class="tx1 wide"><h1>動画で紹介したコスメ</h1><p class="ad">このページには広告（PR）が含まれます。新しく紹介したものから順に並べています。</p>'+''.join(card(x) for x in PICKS)+'</div></main>','html.parser'))
    tile=''.join(f'<a href="#picks">'+(f'<img src="img/{e(x["photo"])}" alt="" loading="lazy">' if x.get('photo') else '')+f'<h3>{e(x["name"])}</h3><p>{e(x["brand"])}</p></a>' for x in PICKS[:3])
    s.select_one('#textures').insert_before(B(f'<section class="seen"><div class="h"><h2>動画で紹介したコスメ</h2><a class="more" href="#picks">すべて見る</a></div><div class="g">{tile}</div></section>','html.parser'))
    s.select_one('#menu nav').insert(0,B('<a href="#picks">動画で紹介したコスメ</a>','html.parser'))
# css
css='\n'.join(x.string for x in s.find_all('style'))
css+='''
.crumb{max-width:1240px;margin:auto;padding:14px var(--g);font-size:13px;color:var(--soft)}
.crumb a{display:inline-block;padding:4px 0;text-decoration:underline;text-underline-offset:3px}
.art .rel{max-width:calc(700px + 2*var(--g));padding-top:0}

.wide{max-width:calc(1000px + 2*var(--g))!important}
.pick{display:grid;grid-template-columns:minmax(0,2fr) minmax(0,3fr);gap:24px 40px;padding:40px 0;border-top:1px solid var(--line)}
.pick:not(:has(img)){grid-template-columns:1fr}.pick>img{aspect-ratio:4/5;height:auto}
.art .pick h2{margin:0 0 8px}.pick dl{margin:16px 0 24px}.pick dt{font-weight:500}.pick dd{margin:0 0 12px}
.pick .go{display:flex;flex-wrap:wrap;gap:12px}.pick .btn{flex:1 1 200px}
.seen{padding:clamp(48px,7vw,96px) var(--g) 0;max-width:1360px;margin:auto}
.seen .h{display:flex;flex-wrap:wrap;gap:8px 32px;justify-content:space-between;align-items:end;margin-bottom:24px}
.seen .g{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px 24px}
.seen .g img{aspect-ratio:4/5;height:auto;margin-bottom:12px}.seen h3{font-size:18px}.seen p{font-size:14px;color:var(--soft)}
@media(max-width:600px){.pick{grid-template-columns:1fr}.seen .g{gap:12px}.seen h3{font-size:15px}}
.skip{position:absolute;left:-999px}.skip:focus{left:8px;top:8px;z-index:9;background:#fff;padding:12px}
'''
open(OUT+'style.css','w').write(css.strip())
rk=lambda k:'https://search.rakuten.co.jp/search/mall/'+U.quote(k)+'/100939/'
am=lambda k:'https://www.amazon.co.jp/s?k='+U.quote(k)
for d in s.select('.shop'):
    k=d['data-kw'];del d['data-kw']
    d.append(B(f'<div class="go"><a class="btn" target="_blank" rel="sponsored noopener" href="{rk(k)}">楽天市場で見る</a><a class="btn alt" target="_blank" rel="sponsored noopener" href="{am(k)}">Amazonで見る</a></div>','html.parser'))
c=''.join(f'<div><h3>{n}</h3>'+''.join(f'<span>{l}</span><i style="--v:{x}" role="img" aria-label="5段階で{x}"></i>' for l,x in zip(('ツヤ感','落ちにくさ','うるおい'),v))+'</div>' for n,*v in [('ツヤ',5,2,4),('マット',1,4,2),('シアー',3,1,4),('ティント',3,5,2)])
s.select_one('#cmp').append(B(c,'html.parser'))
del s.select_one('#cmp')['id']
for x in s.find_all('style'):x.extract()
for a in s.select('a[href^="#"]'):
    h=a['href'][1:]
    if a.get('data-item'):a['href']='/?item='+U.quote(a['data-item'])+'#finder';del a['data-item']
    elif h in P:a['href']=url(h)
    else:a['href']='/#'+h
for i in s.select('img[src],source'):
    for k in('src','srcset'):
        if i.get(k):i[k]='/'+i[k]
for h in s.select('h1'):h.attrs.pop('tabindex',None)
pr,hd,menu,ft=(str(s.select_one(q)) for q in('p.pr','header','#menu','footer'))
titles={k:s.select_one('#v-'+k+' h1').get_text() for k in P}
esc=lambda t:t.replace('&','&amp;').replace('"','&quot;')
FONT='https://fonts.googleapis.com/css2?family=Italiana&family=Shippori+Mincho:wght@500&family=Zen+Kaku+Gothic+New:wght@400;500&display=swap'
def page(k,main,title,desc,img,path,extra='',noindex=False):
    ld=''.join('<script type="application/ld+json">'+json.dumps(x,ensure_ascii=False)+'</script>\n' for x in extra or [])
    can='<meta name="robots" content="noindex">' if noindex else f'<link rel="canonical" href="{SITE}{path}">'
    pre='<link rel="preload" as="image" href="/img/herop.jpg" media="(max-width:760px)">\n<link rel="preload" as="image" href="/img/hero.jpg" media="(min-width:761px)">\n' if k=='home' else ''
    return f'''<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{esc(desc)}">
{can}
<meta property="og:site_name" content="ひとぬり">
<meta property="og:type" content="{'article' if k.startswith('a-') else 'website'}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{SITE}{path}">
<meta property="og:image" content="{SITE}/img/og-{img}.jpg">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#ffffff">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
{pre}<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{FONT}">
<link rel="stylesheet" href="/style.css">
{ld}</head>
<body>
<a class="skip" href="#main">本文へ</a>
{pr}
{hd}
{menu}
{main}
{ft}
<script src="/ads.js"></script>
<script defer src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon='{{"token": "8807a291be014f8f8ee0bc10072c1c5a"}}'></script>
<script src="/site.js"></script>
</body>
</html>
'''
def crumb(ks,last):
    return '<nav class="crumb" aria-label="現在地">'+' ／ '.join([f'<a href="{url(k)}">{"トップ" if k=="home" else titles[k]}</a>' for k in ks]+[last])+'</nav>'
def bl(ks,k):
    return {"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":i+1,"name":'トップ' if x=='home' else titles[x],"item":SITE+url(x)} for i,x in enumerate(ks+[k])]}
arts=[k for k in P if k.startswith('a-')]
for k,v in P.items():
    m=s.select_one('#v-'+k);m.attrs.pop('hidden',None);m['id']='main'
    ex=[]
    if k=='home':ex=[{"@context":"https://schema.org","@type":"WebSite","name":"ひとぬり","alternateName":"HITONURI","url":SITE+'/'}]
    if k in('lip','base','eye','skin','about','picks'):
        m.insert(0,B(crumb(['home'],titles[k]),'html.parser'));ex=[bl(['home'],k)]
    if k in arts:
        m.insert(0,B(crumb(['home',v[4]],titles[k]),'html.parser'))
        o=[a for a in arts if a!=k];o.sort(key=lambda a:P[a][4]!=v[4]);o=o[:3]
        rel=''.join(f'<a href="{url(a)}"><div><h3>{titles[a]}</h3></div><img src="/img/{P[a][3]}.jpg" alt="" loading="lazy" width="900" height="1125"></a>' for a in o)
        m.append(B(f'<section class="rel"><h2>次に読む</h2><div class="list">{rel}</div></section>','html.parser'))
        ex=[bl(['home',v[4]],k),{"@context":"https://schema.org","@type":"Article","headline":titles[k],"description":v[2],"image":f"{SITE}/img/og-{v[3]}.jpg","datePublished":DAY,"dateModified":DAY,"author":{"@type":"Organization","name":"ひとぬり","url":SITE+'/about/'},"publisher":{"@type":"Organization","name":"ひとぬり"},"mainEntityOfPage":SITE+url(k)}]
    os.makedirs(OUT+v[0],exist_ok=True)
    t=v[1] if k=='home' else v[1]+'｜ひとぬり'
    open(OUT+v[0]+('/' if v[0] else '')+'index.html','w').write(page(k,str(m),t,v[2],v[3],url(k),ex))
nf='<main id="main" class="view art"><div class="tx1"><h1>ページが見つかりません</h1><p style="margin:20px 0">移動したか、URLが違うようです。リップの記事か、条件から探すところへどうぞ。</p><p><a class="btn" href="/">トップへ</a></p></div></main>'
open(OUT+'404.html','w').write(page('404',nf,'ページが見つかりません｜ひとぬり','ページが見つかりません。','hero','/404',None,True))
open(OUT+'sitemap.xml','w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<url><loc>{SITE}{url(k)}</loc><lastmod>{DAY}</lastmod></url>\n' for k in P)+'</urlset>\n')
open(OUT+'robots.txt','w').write(f'User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n')
open(OUT+'_headers','w').write('/*\n  X-Content-Type-Options: nosniff\n  X-Frame-Options: DENY\n  Referrer-Policy: strict-origin-when-cross-origin\n  Permissions-Policy: camera=(), microphone=(), geolocation=()\n\n/img/*\n  Cache-Control: public, max-age=604800\n')
open(OUT+'favicon.svg','w').write("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'><rect width='32' height='32' fill='#a80f2c'/><path d='M10 6v20M22 6v20M10 16h12' fill='none' stroke='white' stroke-width='2.4'/></svg>")
i=Image.new('RGB',(180,180),'#a80f2c')
from PIL import ImageDraw as D
d=D.Draw(i)
for b in((52,34,64,146),(116,34,128,146),(52,84,128,96)):d.rectangle(b,fill='white')
i.save(OUT+'apple-touch-icon.png')
for n in{v[3] for v in P.values()}:
    m=Image.open(f'{SRC}img/{n}.jpg');h=int(m.width*630/1200);y={'base':.34,'eye':.4,'skin':.5,'lip':.52}.get(n,.5);t=int((m.height-h)*y);m.crop((0,t,m.width,t+h)).resize((1200,630)).save(OUT+f'img/og-{n}.jpg',quality=84)
open(OUT+'ads.js','w').write(open(ROOT+'ads.js').read())
_='''// 広告の設定。'' の中にIDを入れると、全ページの購入リンクが広告リンクに変わります。
window.ADS={
  rakutenId:'',  // 楽天アフィリエイトのID
  amazonTag:''   // AmazonアソシエイトのトラッキングID（例 xxxx-22）
};
'''
js=open(SRC+'template.html').read().split('<script>')[-1].split('</script>')[0]
fin=js[js.index('// 条件から探す'):js.index("all('[data-item]')")]
rail=js[js.index('// 質感の横スクロール'):js.index('// ページの切り替え')]
ind=lambda t:'\n'.join('  '+l if l else l for l in t.strip().split('\n'))
open(OUT+'site.js','w').write('''{
const AFF=window.ADS||{};
const $=i=>document.getElementById(i),all=(s,r=document)=>[...r.querySelectorAll(s)];

// 普通のリンクを広告リンクに変える（IDがなければそのまま）
const ad=u=>{
  if(u.includes('rakuten.co.jp')&&AFF.rakutenId)return 'https://hb.afl.rakuten.co.jp/hgc/'+AFF.rakutenId+'/?pc='+encodeURIComponent(u);
  if(u.includes('amazon.co.jp')&&AFF.amazonTag)return u+'&tag='+encodeURIComponent(AFF.amazonTag);
  return u;
};
const rakuten=(kw,min,max)=>{
  const q=[min&&'min='+min,max&&'max='+max].filter(Boolean).join('&');
  return ad('https://search.rakuten.co.jp/search/mall/'+encodeURIComponent(kw)+'/100939/'+(q?'?'+q:''));
};
const amazon=kw=>ad('https://www.amazon.co.jp/s?k='+encodeURIComponent(kw));
all('.shop a,.pick .go a').forEach(a=>a.href=ad(a.href));
if(AFF.amazonTag){
  const p=document.createElement('p');p.textContent='Amazonのアソシエイトとして、ひとぬりは適格販売により収入を得ています。';
  document.querySelector('footer .logo').parentNode.append(p);
}

// メニュー
const menu=$('menu');
$('open').addEventListener('click',()=>menu.showModal());
$('close').addEventListener('click',()=>menu.close());
all('a',menu).forEach(a=>a.addEventListener('click',()=>menu.close()));

if($('ff')){
'''+ind(fin)+'''
  const want=new URLSearchParams(location.search).get('item');
  if(want&&Object.hasOwn(ITEMS,want))setItem(want);

'''+ind(rail)+'''
}
}
''')
