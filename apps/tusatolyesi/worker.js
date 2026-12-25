import {classroom} from './classroom.js'
const random=()=>crypto.randomUUID().replaceAll('-','')
const reply=(data,status=200)=>Response.json(data,{status,headers:{'Cache-Control':'no-store','X-Content-Type-Options':'nosniff'}})
const expired=()=>reply({expired:true,error:'Oturum sona erdi. Yeniden giriş yap.'})
export default {
 async fetch(request,env){
  const url=new URL(request.url)
  if(url.pathname!='/class'||request.method!=='POST')return new Response('Not found',{status:404})
  if(request.headers.get('Origin')!==url.origin||request.headers.get('Content-Type')!=='application/json')return reply({},403)
  if(Number(request.headers.get('Content-Length'))>16000000)return reply({error:'Dosya çok büyük.'})
  return env.SCHOOL.get(env.SCHOOL.idFromName('tusatolyesi')).fetch(request)
 }
}
export class School{
 constructor(ctx,env){
  this.ctx=ctx;this.env=env
  this.sql=(...a)=>ctx.storage.sql.exec(...a)
  this.sql('CREATE TABLE IF NOT EXISTS data(k TEXT, part INTEGER, val TEXT, PRIMARY KEY(k,part))')
  this.sql('CREATE TABLE IF NOT EXISTS sessions(token TEXT PRIMARY KEY, uid TEXT, expires INTEGER, auth TEXT)')
  this.sql('CREATE TABLE IF NOT EXISTS teachers (name TEXT PRIMARY KEY, salt TEXT NOT NULL, hash TEXT NOT NULL)')
  this.attempts=new Map()
 }
 get(k){let v=this.sql('SELECT val FROM data WHERE k=? ORDER BY part',k).toArray().map(x=>x.val).join('');return v?JSON.parse(v):null}
 set(k,data){
  const str=JSON.stringify(data)
  this.sql('DELETE FROM data WHERE k=?',k)
  for(let i=0;i<str.length;){
   let end=i+240000
   if(/[\uD800-\uDBFF]/.test(str.charAt(end-1)))end--
   this.sql('INSERT INTO data VALUES(?,?,?)',k,i,str.slice(i,end))
   i=end
  }
 }
 async fetch(req){
  try{
   const q=await req.json(),ip=req.headers.get('CF-Connecting-IP')||'local'
   if(q.op==='status')return reply({setup:false,local:true,links:['https://tusatolyesi.furkankale.com']})
   if(['enter','login','register'].includes(q.op)){
    const key=q.op+ip,now=Date.now()
    let a=this.attempts.get(key)
    if(!a||a.until<now){a={n:0,until:now+60000};this.attempts.set(key,a)}
    if(++a.n>(q.op==='enter'?120:8))return reply({error:'Bir dakika sonra tekrar dene.'})
    if(this.attempts.size>10000)for(const [k,v] of this.attempts)if(v.until<now)this.attempts.delete(k)
   }
   if(q.op==='register'||q.op==='login'&&q.name){
    const name=typeof q.name==='string'?q.name.trim().normalize('NFKC').toLocaleLowerCase('tr-TR'):''
    if(!/^[\p{L}\p{N}_.-]{3,32}$/u.test(name)||typeof q.pin!=='string'||!/^\d{8,12}$/.test(q.pin))return reply({error:'Kullanıcı adı 3–32 karakter olmalı ve boşluk içermemeli. PIN 8–12 rakam olmalı.'})
    const account=this.sql('SELECT salt,hash FROM teachers WHERE name=?',name).toArray()[0]
    if(q.op==='register'&&account)return reply({error:'Bu kullanıcı adı zaten kullanılıyor.'})
    const salt=account?.salt||random()
    const enc=new TextEncoder()
    const key=await crypto.subtle.importKey('raw',enc.encode(q.pin),'PBKDF2',false,['deriveBits'])
    const bits=await crypto.subtle.deriveBits({name:'PBKDF2',hash:'SHA-256',salt:enc.encode(salt),iterations:100000},key,256)
    const hash=Array.from(new Uint8Array(bits),x=>x.toString(16).padStart(2,'0')).join('')
    if(q.op==='login'&&account?.hash!==hash)return reply({error:'Kullanıcı adı veya PIN hatalı.'})
    return this.ctx.storage.transactionSync(()=>{
     if(q.op==='register'){
      if(this.sql('SELECT name FROM teachers WHERE name=?',name).toArray().length)return reply({error:'Bu kullanıcı adı zaten kullanılıyor.'})
      this.sql('INSERT INTO teachers VALUES(?,?,?)',name,salt,hash)
     }
     return this.handle(q,{role:'teacher',owner:name})
    })
   }
   return this.ctx.storage.transactionSync(()=>this.handle(q))
  }catch{return reply({error:'İstek işlenemedi. Bilgilerini kontrol et.'})}
 }
 handle(q,teacher){
  const now=Date.now(),token=typeof q.token==='string'?q.token:''
  let auth,creating=false
  if(q.op==='logout'){this.sql('DELETE FROM sessions WHERE token=?',token);return reply({})}
  if(teacher){auth=teacher;creating=true;q.op='list'}
  else if(q.op==='login'||q.op==='enter'){
   creating=true;auth={}
   if(q.op==='login'){
    if(!this.env.TEACHER_PIN||q.pin!==this.env.TEACHER_PIN)return reply({error:'PIN hatalı.'})
    auth.role='teacher';q.op='list'
   }
  }else{
   let row=this.sql('SELECT auth FROM sessions WHERE token=? AND expires>?',token,now).toArray()[0]
   if(!row)return expired()
   auth=JSON.parse(row.auth)
  }
  const allRooms=this.get('rooms')||[]
  const owns=r=>(r.owner||'')===(auth.owner||'')
  const db={rooms:auth.role==='teacher'?allRooms.filter(owns):allRooms}
  const room=db.rooms.find(r=>r.code===q.code)
  if(auth.role==='student'&&q.op==='poll'){
   if(!room||room.code!==auth.code)return expired()
   const {users,...settings}=room
   return reply(room.rev===q.rev?{}:{settings})
  }
  if(q.op==='enter'&&room&&room.users.length>=120&&!room.users.some(u=>u.name.toLocaleLowerCase('tr-TR')===String(q.name).trim().toLocaleLowerCase('tr-TR')))return reply({error:'Sınıf dolu.'})
  const op=q.op
  if(op==='progress'){
   const p=q.progress
   if(!p||JSON.stringify(p).length>3500000||!Number.isInteger(p.id)||p.id< -1||p.id>=150||![0,1,2].includes(p.preferred)||!p.ex.every(x=>[0,1,2].includes(x)))return reply({error:'Kayıt boyutunu veya ders ayarlarını kontrol et.'})
   for(const key of ['days','mistakes','records'])if(!Object.values(p[key]).every(Number.isFinite))return reply({error:'Geçersiz kayıt.'})
   for(const d of Object.values(p.docs))if(!Number.isFinite(d.score)||d.img&&!/^data:image\/jpeg;base64,[a-zA-Z0-9+/=]+$/.test(d.img))return reply({error:'Belge okunamadı.'})
   for(const d of Object.values(p.drafts))if(!Number.isFinite(d.time)||d.meter&&![d.meter.total,d.meter.correct,d.meter.back,d.meter.chain].every(Number.isFinite))return reply({error:'Taslak okunamadı.'})
   const u=room?.users.find(x=>x.id===auth.id)
   if(u)u.progress={done:u.done||[]}
  }
  let dirty=false,data
  try{data=classroom(db,auth,q,()=>dirty=true,()=>{let id;do{id=random()}while(op==='create'&&allRooms.some(r=>r.code===id.slice(0,8).toUpperCase()));return id})}catch(e){return reply({error:e instanceof TypeError?'Geçersiz istek.':e.message})}
  if(dirty){
   if(op==='create')db.rooms.at(-1).owner=auth.owner||'';
   for(const r of db.rooms)for(const u of r.users){
    if(u.progress){this.set('p:'+u.id,u.progress);u.done=u.progress.done}
    delete u.progress
   }
   this.set('rooms',auth.role==='teacher'?[...allRooms.filter(r=>!owns(r)),...db.rooms]:db.rooms)
  }
  if(op==='enter')data.progress=this.get('p:'+auth.id)
  if(op==='roster')for(const user of data.users)user.progress=this.get('p:'+user.id)
  if(creating){
   this.sql('DELETE FROM sessions WHERE expires<=? OR uid=?',now,auth.id||'-')
   data.token=random()+random()
   this.sql('INSERT INTO sessions VALUES(?,?,?,?)',data.token,auth.id||'',now+43200000,JSON.stringify(auth))
  }else if(op==='progress')this.sql('UPDATE sessions SET auth=? WHERE token=?',JSON.stringify(auth),token)
  return reply(data)
 }
}
