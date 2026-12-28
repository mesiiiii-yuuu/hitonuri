{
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
  // 条件から探す
  const ITEMS={'リップ':['ツヤ','マット','シアー','ティント'],'クッションファンデ':['ツヤ','セミマット','カバー力'],'アイシャドウ':['マット','パール','ラメ'],'美容液':['保湿','ハリ','トライアル']};
  const PRICE=[['1,500円まで',0,1500],['1,500〜4,000円',1500,4000],['4,000〜8,000円',4000,8000],['決めない',0,0]];
  const f={i:'リップ',t:'ツヤ',p:1};
  const chips=(id,arr,sel)=>$(id).innerHTML=arr.map((x,n)=>`<label><input type="radio" id="${id}${n}" name="${id}" value="${x}"${x===sel?' checked':''}><span>${x}</span></label>`).join('');
  const show=()=>{
    const [l,a,b]=PRICE[f.p],kw=f.i+' '+f.t;
    $('fo').textContent=`${f.t}の${f.i}${b?'を、'+l+'で':'を、予算を決めずに'}`;
    $('gr').href=rakuten(kw,a,b);$('ga').href=amazon(kw);
  };
  const setItem=i=>{f.i=i;f.t=ITEMS[i][0];chips('fi',Object.keys(ITEMS),i);chips('ft',ITEMS[i],f.t);show()};
  chips('fp',PRICE.map(x=>x[0]),PRICE[f.p][0]);setItem('リップ');
  $('ff').addEventListener('change',e=>{
    const {name,value}=e.target;
    if(name==='fi'){f.i=value;f.t=ITEMS[value][0];chips('ft',ITEMS[value],f.t)}
    if(name==='ft')f.t=value;
    if(name==='fp')f.p=PRICE.findIndex(x=>x[0]===value);
    show();
  });
  $('ff').addEventListener('submit',e=>e.preventDefault());
  const want=new URLSearchParams(location.search).get('item');
  if(want&&Object.hasOwn(ITEMS,want))setItem(want);

  // 質感の横スクロール
  const rail=$('rail'),tabs=all('button',$('tabs')),calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
  const cur=()=>Math.round(rail.scrollLeft/rail.clientWidth)||0;
  const to=n=>rail.scrollTo({left:Math.max(0,Math.min(3,n))*rail.clientWidth,behavior:calm?'auto':'smooth'});
  tabs.forEach((b,n)=>b.addEventListener('click',()=>to(n)));
  rail.addEventListener('scroll',()=>{const n=cur();tabs.forEach((b,i)=>b.setAttribute('aria-pressed',i===n))},{passive:true});
  rail.addEventListener('keydown',e=>{const d={ArrowRight:1,ArrowLeft:-1}[e.key];if(d){e.preventDefault();to(cur()+d)}});
}
}
