const {chromium}=require('playwright');const D=require('path').join(__dirname,'..')+'/';const fs=require('fs');
const b64=(f,m)=>`data:${m};base64,`+fs.readFileSync(D+f).toString('base64');
const font=w=>`@font-face{font-family:T;font-weight:${w[0]};src:url(${b64('fonts/Tajawal-'+w[1]+'.ttf','font/ttf')})}`;
const css=[[300,'Light'],[400,'Regular'],[500,'Medium'],[700,'Bold']].map(font).join('')+`*{box-sizing:border-box;margin:0}body{width:1920px;height:1080px;font-family:T;direction:rtl;color:#2d2924;position:relative;overflow:hidden}`;
const C={A:['#F1ECE2','#D8C09C','#24513F','#C9A468'],B:['#EADFCF','#D5C4AC','#6C543F','#23272E']};
const low=(a,t,s)=>`<div style="position:absolute;right:80px;bottom:72px;background:rgba(250,247,241,.93);padding:26px 38px 22px;border-right:7px solid ${a=='A'?'#24513F':'#23272E'}"><div style="font-size:25px;color:#6d6459;font-weight:500">${a=='A'?'الشقة الأولى':'الشقة الثانية'}</div><div style="font-size:50px;font-weight:700;line-height:1.25">${t}</div><div style="font-size:30px;margin-top:4px">${s}</div><div style="display:flex;margin-top:16px">${C[a].map(c=>`<i style="width:58px;height:16px;background:${c};border:1px solid #cfc6b8"></i>`).join('')}</div></div>`;
const L={
A0:low('A','أوف وايت وخشب أرو فاتح','مطبخ 2.80 × 2.65 م  |  حمام 1.80 × 2.65 م'),
A1:low('A','المطبخ','ضلف أوف وايت، ووحدات علوية خشب أرو فاتح'),
A2:low('A','خلفية المطبخ','سيراميك مترو أوف وايت 7.5 × 15 سم'),
A3:low('A','ركن الثلاجة','عمود تخزين بجانب الثلاجة'),
A4:low('A','الحمام','حائط واحد أخضر زجاجي، والباقي فاتح'),
A5:low('A','وحدة الحوض','مرآة بإضاءة مخفية وخلاطات ذهبي مطفي'),
A6:low('A','البانيو','سيراميك طولي 7.5 × 30 سم'),
B0:low('B','بيج كشمير وخشب جوز','مطبخ 2.80 × 3.50 م  |  حمام 1.80 × 3.00 م'),
B1:low('B','المطبخ','ضلف كشمير، ووحدات علوية أوف وايت'),
B2:low('B','ركن السفرة','ترابيزة 4 أفراد وتجليد خشب جوز'),
B3:low('B','الحوض والأجهزة','رخام بيج فاتح وخلفية بورسلين 60 × 60'),
B4:low('B','الحمام','حائط واحد كحلي غامق بعروق ذهبية'),
B5:low('B','وحدة الحوض','خشب جوز وخلاطات أسود مطفي'),
B6:low('B','حوضين في الطرقة','نفس حائط الحمام الغامق')};
const sw=(i,t,s)=>`<div style="width:312px"><div style="height:470px;background:url(${b64('o/'+i+'.png','image/png')}) center/cover"></div><div style="font-size:31px;font-weight:700;margin-top:22px;line-height:1.3">${t}</div><div style="font-size:26px;margin-top:8px;line-height:1.45;color:#5a5249">${s}</div></div>`;
const board=(a,items,p)=>`<div style="position:absolute;inset:0;background:#F6F2EA;padding:92px 100px"><div style="font-size:66px;font-weight:700">خامات ${a=='A'?'الشقة الأولى':'الشقة الثانية'}</div><div style="font-size:32px;margin-top:6px;color:#5a5249">مقاسات منتشرة في محلات السيراميك</div><div style="display:flex;justify-content:space-between;margin-top:44px">${items.map(x=>sw(...x)).join('')}</div><div style="font-size:30px;margin-top:44px">${p}</div></div>`;
(async()=>{const b=await chromium.launch();const pg=await b.newPage({viewport:{width:1920,height:1080}});
const shot=async(n,h)=>{await pg.setContent(`<style>${css}</style><body>${h}</body>`);await pg.evaluate(()=>document.fonts.ready);await pg.screenshot({path:D+'o/'+n+'.png',omitBackground:true})};
for(const k in L)await shot('L_'+k,L[k]);
const plan=(f,t,c)=>`<div style="width:780px"><div style="height:560px;background:#fff url(${b64('o/'+f,'image/jpeg')}) center/118%;border-bottom:10px solid ${c}"></div><div style="font-size:42px;font-weight:700;margin-top:24px">${t}</div></div>`;
await shot('intro',`<div style="position:absolute;inset:0;background:#F6F2EA;padding:84px 130px"><div style="font-size:84px;font-weight:700">شقتين لإخوات، كل شقة بلونها</div><div style="font-size:36px;margin-top:4px;color:#5a5249">تصميم المطبخ والحمام على مقاسات الرسم</div><div style="display:flex;justify-content:space-between;margin-top:40px">${plan('planA.jpg','الأولى: أوف وايت وأخضر','#24513F')}${plan('planB.jpg','الثانية: بيج وكحلي','#23272E')}</div></div>`);
if(fs.existsSync(D+'o/s_fl_B.png')){
await shot('boardA',board('A',[['s_fl_A','الأرضيات','بورسلين 60 × 60<br>أوف وايت مطفي'],['s_sx_A','خلفية المطبخ','سيراميك مترو 7.5 × 15<br>أوف وايت لامع'],['s_bwx_A','حوائط الحمام','بورسلين 60 × 120<br>رخامي فاتح'],['s_dk_A','الحائط الغامق','سيراميك 7.5 × 30<br>أخضر زجاجي'],['s_wood_A','الخشب','قشرة أو ميلامين<br>أرو فاتح']],'دهان الحوائط: أوف وايت، أقرب درجة RAL 9010 &nbsp;|&nbsp; الإكسسوارات: ذهبي مطفي'));
await shot('boardB',board('B',[['s_fl_B','الأرضيات','بورسلين 60 × 60<br>بيج مطفي'],['s_sx_B','خلفية المطبخ','بورسلين 60 × 60<br>رخامي بيج'],['s_bwx_B','حوائط الحمام','بورسلين 60 × 120<br>رخامي كريمي'],['s_dk_B','الحائط الغامق','بورسلين 60 × 120<br>كحلي بعروق ذهبية'],['s_wood_B','الخشب','قشرة أو ميلامين<br>جوز']],'دهان الحوائط: بيج فاتح، أقرب درجة RAL 1013 &nbsp;|&nbsp; الإكسسوارات: أسود مطفي'));}
await b.close()})();
