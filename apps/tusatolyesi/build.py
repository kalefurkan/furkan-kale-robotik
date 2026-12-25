from pathlib import Path
source=Path(__file__).resolve().parents[3]/'klavye-atolyesi/index.html'
s=source.read_text()
api=s[s.index("function classroom("):s.index('\n/*\n-->')]
Path('classroom.js').write_text('export '+api)
s=s[s.index('<!doctype html>'):]
s=s.replace('Sınıf ağı · ','Çevrimiçi · ').replace('Öğrenci adresi <b>','Öğrenci adresi <b>').replace(' · Aynı ağda sunucuyu açık tut.','')
s=s.replace('Her seferinde aynı takma adı kullan.','Adını veya özel bilgilerini yazma. Takma adın, belgelerin ve ilerlemen bu sınıf için sunucuda saklanır.').replace('Aynı sınıfta aynı adla girenler aynı ilerlemeyi görür.', 'Aynı sınıf kodu ve takma adla girenler aynı kayda erişebilir.')
s=s.replace('<title>Tuş Atölyesi</title>', '<title>Tuş Atölyesi | Furkan Kale</title>')
s=s.replace('polling=setInterval(pollRoom,2200)','polling=setInterval(()=>{if(!document.hidden)pollRoom()},5000)').replace('saveTimer=setTimeout(flushProgress,600)','saveTimer=setTimeout(flushProgress,2500)')
s=s.replace('startGate()\n</script>',"""document.addEventListener('visibilitychange',()=>{if(role==='student'){if(document.hidden)flushProgress();else pollRoom()}})
startGate()
</script>""")
logo=Path("../../assets/logos/tusatolyesi.svg").read_bytes()
Path("public/logo.svg").write_bytes(logo)
import base64
s=s.replace("data:image/svg+xml;base64,"+base64.b64encode(logo).decode(),"/logo.svg?v=orbit")
s=s.replace("let t=mode==='teacher',known=", "let t=mode!=='student',register=mode==='register',legacy=mode==='legacy',known=")
s=s.replace("t?'Öğretmen girişi':'Sınıfına katıl'", "register?'Öğretmen hesabı oluştur':t?'Öğretmen girişi':'Sınıfına katıl'")
start=s.index("t?authInfo.local?`<p>")
end=s.index(":`${remember?",start)
s=s[:start]+"""t?`<div class="tabs"><button type="button" onclick="signIn('teacher')">Giriş</button><button type="button" onclick="signIn('register')">Kayıt ol</button><button type="button" onclick="signIn('legacy')">Eski PIN</button></div>
 ${legacy?'<p>Önceden oluşturulan sınıflar için yönetici PIN’ini kullan.</p>':'<label>Kullanıcı adı<input name="username" required minlength="3" maxlength="32" autocomplete="username"></label>'}
 <label>Öğretmen PIN’i<input type="password" inputmode="numeric" required name="pin" pattern="[0-9]{${legacy?6:8},12}" autocomplete="${register?'new-password':'current-password'}"></label>
 ${register?'<label>PIN tekrarı<input name="again" type="password" inputmode="numeric" required autocomplete="new-password"></label><p>8–12 rakamdan oluşan bir PIN seç ve güvenli bir yerde sakla.</p>':''}`"""+s[end:]
s=s.replace("authInfo.setup&&v.pin!==v.again","register&&v.pin!==v.again")
s=s.replace("api('login',{pin:v.pin})","api(register?'register':'login',{name:legacy?'':v.username,pin:v.pin})")
s=s.replace('autocomplete="username"></label>', 'autocomplete="username" autocapitalize="none" spellcheck="false"></label><small>3–32 karakter. Harf, rakam, nokta, tire veya alt çizgi kullan.</small>')
s=s.replace("""'<button class="primary">Giriş yap →</button>'""", """'<button class="primary">'+(register?'Hesap oluştur':'Giriş yap →')+'</button>'""")
s=s.replace(" $('access').onsubmit=", """ $('access').addEventListener('invalid',e=>{
  if(t)$('accessError').textContent=e.target.name==='pin'?'PIN '+(legacy?'6–12':'8–12')+' rakam olmalı.':e.target.validationMessage
 },true)
 $('access').onsubmit=""")
Path("public/index.html").write_text(s)
