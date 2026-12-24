const {chromium}=require('playwright'),fs=require('fs');const D=require('path').join(__dirname,'..')+'/';
const b=(f,m)=>`data:${m};base64,`+fs.readFileSync(D+f).toString('base64');
const css=`@font-face{font-family:T;src:url(${b('fonts/Tajawal-Bold.ttf','font/ttf')})}*{margin:0;box-sizing:border-box}body{width:1080px;height:1920px;font-family:T;direction:rtl;position:relative;overflow:hidden;color:#fff;text-align:center}div{position:absolute}`;
const N='#18243a',O='#f0a63a',logo=b('o/logo_big.png','image/png');
const head=t=>`<div style="inset:0 0 auto 0;height:420px;background:${N};border-bottom:10px solid ${O}"></div><div style="left:50px;right:50px;top:140px;font-size:104px;line-height:1.16">${t}</div><div style="left:0;right:0;top:1635px;bottom:0;background:${N};border-top:10px solid ${O}"></div><img src="${logo}" style="position:absolute;left:440px;top:1660px;width:200px">`;
const cap=(t,s)=>`<div style="right:50px;top:1330px;background:rgba(24,36,58,.94);border-right:10px solid ${O};padding:26px 38px 16px;text-align:right"><p style="font-size:68px;line-height:1.15">${t}</p><p style="font-size:44px;line-height:1.35;color:#e7dcc8">${s}</p></div>`;
const end=(t,s)=>`<div style="inset:0;background:${N}"></div><img src="${logo}" style="position:absolute;left:290px;top:330px;width:500px"><div style="left:60px;right:60px;top:900px;font-size:118px;line-height:1.2">${t}</div><div style="left:60px;right:60px;top:1240px;font-size:62px;line-height:1.4;color:${O}">${s}</div>`;
const X={
r1_head:`<div style="left:0;right:0;top:865px;height:190px;background:${N};border-top:8px solid ${O};border-bottom:8px solid ${O}"></div><div style="left:0;right:0;top:893px;font-size:122px;line-height:1.2">تختار أنهي شقة؟</div><div style="right:44px;top:150px;width:150px;height:150px;background:#1d5a45;font-size:120px;line-height:172px">1</div><div style="right:44px;top:1100px;width:150px;height:150px;background:${N};font-size:120px;line-height:172px">2</div>`,
r1_end:end('1 ولا 2؟','اكتب رقمك في التعليقات<br>والفيديو كامل على قناة<br>اسأل مهندس'),
r2_head:head('حيطة واحدة غامقة<br>غيّرت الحمام كله'),
r2_1:cap('أخضر زجاجي','سيراميك 7.5 × 30 سم'),r2_2:cap('مرآة بإضاءة مخفية','وخلاطات ذهبي مطفي'),r2_3:cap('باقي الحوائط فاتحة','عشان الحمام مايضيقش'),r2_4:cap('أو كحلي بعروق ذهبية','بورسلين 60 × 120 سم'),r2_5:cap('خشب جوز','وخلاطات أسود مطفي'),
r2_end:end('أخضر ولا كحلي؟','الفيديو كامل على قناة<br>اسأل مهندس'),
r3_head:head('مطبخين عرض 2.80 م<br>وفيهم كل ده؟'),
r3_1:cap('غسالة وغسالة أطباق','تحت الرخامة، من غير زحمة'),r3_2:cap('خلفية أوف وايت لامعة','بتعكس النور في المكان'),r3_3:cap('عمود تخزين','في المساحة جنب الثلاجة'),r3_4:cap('ضلف كشمير فاتح','ووحدات علوية أوف وايت'),r3_5:cap('سفرة 4 أفراد','لازقة في الحيطة'),r3_6:cap('إضاءة مخفية','تحت الوحدات العلوية'),
r3_end:end('عندك مطبخ صغير؟','الفيديو كامل بالمقاسات<br>على قناة اسأل مهندس')};
(async()=>{const br=await chromium.launch();const p=await br.newPage({viewport:{width:1080,height:1920}});for(const k in X){await p.setContent(`<style>${css}</style>${X[k]}`);await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:D+'r/'+k+'.png',omitBackground:true})}await br.close()})()
