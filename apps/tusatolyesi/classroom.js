export function classroom(db,auth,req,save,random){
 const {op,code}=req
 function requireIt(ok,msg='İşlem yapılamadı.'){if(!ok)throw Error(msg)}
 const room=db.rooms.find(r=>r.code===code)
 const settings=r=>({code:r.code,name:r.name,grade:r.grade,off:r.off,rev:r.rev,jobs:r.jobs})
 const admin=()=>({rooms:db.rooms.map(settings)})
 const nick=x=>x.trim().normalize('NFC').toLocaleLowerCase('tr-TR')
 if(op==='enter'){
  requireIt(room,'Sınıf kodunu kontrol et.')
  const name=String(req.name).normalize('NFC').trim().replace(/\s+/g,' ')
  requireIt(/^[\p{L}\p{N} _.-]{2,24}$/u.test(name),'2–24 karakterlik bir takma ad kullan.')
  let user=room.users.find(u=>nick(u.name)===nick(name))
  if(!user){user={name,id:random(),progress:null};room.users.push(user);save()}
  auth.role='student';auth.id=user.id;auth.code=code
  return {settings:settings(room),name:user.name,progress:user.progress}
 }
 if(auth.role==='student'){
  requireIt(room&&auth.code===code,'Sınıfa yeniden katıl.')
  const user=room.users.find(u=>u.id===auth.id)
  requireIt(!!user,'Oturum sona erdi.')
  if(op==='poll')return req.rev===room.rev?{}:{settings:settings(room)}
  requireIt(op==='progress')
  const p=req.progress
  requireIt(Array.isArray(p.done)&&p.done.every(v=>Number.isInteger(v)&&v>=0&&v<150)&&Array.isArray(p.log)&&p.log.length<=500&&p.person&&typeof p.person.avatar==='string')
  requireIt([p.topSpeed||0,p.bonus,p.person.daily,p.person.goal,p.streak||0].every(v=>Number.isFinite(v)&&v>=0&&v<1e8))
  requireIt(p.log.every(l=>Number.isFinite(l.wpm)&&typeof l.label==='string'))
  p.person.name=user.name;p.person.grade=room.grade;p.person.group=room.name;p.person.num=''
  p.done=[...new Set([...(user.progress?.done||[]),...p.done.filter(i=>!room.off.includes('l'+i)||auth.openId===i)])]
  user.progress=p;auth.openId=room.off.includes('l'+p.id)?null:p.id;save();return {}
 }
 requireIt(auth.role==='teacher','Öğretmen girişi gerekli.')
 if(op==='list')return admin()
 if(op==='create'){
  const name=String(req.name).trim()
  requireIt(name&&name.length<=35&&[5,6,7,8].includes(req.grade),'Sınıf bilgilerini kontrol et.')
  let c
  do{c=random().slice(0,8).toUpperCase()}while(db.rooms.some(r=>r.code===c))
  db.rooms.push({code:c,name,grade:req.grade,off:[],jobs:[],rev:1,users:[]});save()
  return {...admin(),code:c}
 }
 requireIt(room)
 if(op==='roster')return {users:room.users}
 if(op==='settings'){
  requireIt(req.rev===room.rev,'Ayarlar değişmiş. Sayfayı yenile ve tekrar giriş yap.')
  requireIt(Array.isArray(req.off)&&req.off.every(k=>typeof k==='string')&&Array.isArray(req.jobs))
  room.off=req.off;room.jobs=req.jobs
 }else if(op==='import'){
  for(const p of req.students){
   let name=p.person.name.replace(/[^\p{L}\p{N} _.-]/gu,'').replace(/\s+/g,' ').trim().slice(0,19).trim()||'Öğrenci';if(name.length<2)name+='1';let base=name,i=1
   while(room.users.some(u=>nick(u.name)===nick(name)))name=base+'-'+(++i)
   p.person.name=name;p.person.num='';p.person.grade=room.grade;p.person.group=room.name
   room.users.push({name,id:random(),progress:p})
  }
  for(let j of req.jobs)if(!room.jobs.some(x=>x.name===j.name&&x.text===j.text))room.jobs.push({...j,id:random()})
 }else requireIt(false)
 room.rev++;save();return admin()
}

