const {chromium}=require('playwright'),fs=require('fs');const D=require('path').join(__dirname,'..')+'/';
const b=(f,m)=>`data:${m};base64,`+fs.readFileSync(D+f).toString('base64');
const css=`@font-face{font-family:T;src:url(${b('fonts/Tajawal-Bold.ttf','font/ttf')})}*{margin:0;box-sizing:border-box}body{width:1920px;height:1080px;font-family:T;direction:rtl;position:relative;overflow:hidden;background:#18243a;color:#fff}
.i{position:absolute;top:0;width:1060px;height:830px;background-size:cover;filter:contrast(1.06) saturate(1.12)}
.p{position:absolute;top:44px;font-size:84px;line-height:1;padding:28px 44px 14px}`;
const h=`<div class="i" style="right:0;background-image:url(${b('k/A4_2.png','image/png')});background-position:8% 40%;background-size:1660px;clip-path:polygon(140px 0,100% 0,100% 100%,60px 100%)"></div>
<div class="i" style="left:0;background-image:url(${b('k/B4_2.png','image/png')});background-position:14% 40%;background-size:1660px;clip-path:polygon(0 0,988px 0,908px 100%,0 100%)"></div>
<div class="p" style="right:48px;background:#1d5a45">الأولى</div><div class="p" style="left:48px;background:#18243a">الثانية</div>
<div style="position:absolute;left:0;right:0;bottom:0;height:250px;background:#18243a;border-top:12px solid #f0a63a"></div>
<div style="position:absolute;right:150px;bottom:8px;font-size:160px;line-height:1.08;white-space:nowrap">تختار أنهي شقة؟</div>
<img src="${b('o/logo_big.png','image/png')}" style="position:absolute;left:56px;bottom:8px;width:226px">`;
(async()=>{const br=await chromium.launch();const p=await br.newPage({viewport:{width:1920,height:1080}});await p.setContent(`<style>${css}</style>${h}`);await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:D+'v_out/thumb.jpg',type:'jpeg',quality:92});await br.close()})()
