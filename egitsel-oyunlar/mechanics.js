export function sandLab({stage,hud,say,button,finish}) {
  stage.innerHTML='<h2>Kumu akıt, yönünü değiştir</h2><p>Alanı basılı tutarak kum ekle. Yerçekimini çevir ve kumun yeni bir köşede birikmesini izle.</p><canvas width="450" height="270" aria-label="Kum simülasyonu"></canvas><div class="toolbar"></div>';
  const canvas=stage.querySelector('canvas'), ctx=canvas.getContext('2d');
  const tools=stage.querySelector('.toolbar');
  const width=90,height=54, cells=new Uint8Array(width*height);
  const colors=['','#eea53c','#bf677c','#519a91','#655dc2'];
  let dx=0,dy=1,point=null,color=1,grains=0,frame=0;
  const tested=new Set();
  function pour(x,y) {
    for(let offset=-2;offset<=2;offset++) {
      const col=x+offset;
      const index=y*width+col;
      if(col>=0&&col<width&&y>=0&&y<height&&!cells[index]) { cells[index]=color; grains++; }
    }
  }
  function position(event) {
    const rect=canvas.getBoundingClientRect();
    point=[Math.floor((event.clientX-rect.left)/rect.width*width),Math.floor((event.clientY-rect.top)/rect.height*height)];
  }
  canvas.onpointerdown=event=>{ canvas.setPointerCapture(event.pointerId); color=color%4+1; position(event); pour(...point); };
  canvas.onpointermove=event=>{if(canvas.hasPointerCapture(event.pointerId)) position(event);};
  canvas.onlostpointercapture=()=>{point=null;};
  const directions=[['Aşağı',0,1],['Sol',-1,0],['Yukarı',0,-1],['Sağ',1,0]];
  for(const [name,x,y] of directions) button(tools,name,()=>{
    dx=x;dy=y;
    if(grains) tested.add(name);
    hud.textContent=tested.size+' / 2 yön';
    say('Yerçekimi · '+name);
  });
  button(tools,'Kum ekle',()=>{color=color%4+1;for(let i=0;i<10;i++)pour(42+i,22+i%3);});
  button(tools,'Temizle',()=>{cells.fill(0);grains=0;});
  button(tools,'Tamamla',()=>tested.size>=2?finish():say('Kum ekle ve iki farklı yerçekimi yönü dene.'),true);
  function tick(){
    if(!canvas.isConnected)return;
    if(point)pour(...point);
    for(let row=0;row<height;row++)for(let col=0;col<width;col++){
      const x=dx>0?width-1-col:col, y=dy>0?height-1-row:row, index=y*width+x;
      if(!cells[index])continue;
      const side=(x+y+frame)%2?1:-1;
      for(const shift of [0,side,-side]){
        const nx=x+dx+shift*dy,ny=y+dy+shift*dx,j=ny*width+nx;
        if(nx<0||ny<0||nx>=width||ny>=height||cells[j])continue;
        cells[j]=cells[index];cells[index]=0;break;
      }
    }
    frame++;
    ctx.clearRect(0,0,450,270);
    for(let i=0;i<cells.length;i++)if(cells[i]){ctx.fillStyle=colors[cells[i]];ctx.fillRect((i%width)*5,Math.floor(i/width)*5,5,5);}
    requestAnimationFrame(tick);
  }
  tick();
}

export function fallingLetters({stage,hud,say,button,finish}, rain) {
  stage.innerHTML='<h2>Harfleri yere değmeden yakala</h2><p>Hedefin üzerindeki harfe bas veya hedefe dokun.</p><div class="scenery letter-field"></div><div class="toolbar"></div>';
  const field=stage.querySelector('.letter-field'), tools=stage.querySelector('.toolbar');
  const letters=[...'fasjkldöç']; const fruits=['🍎','🍐','🍊','🍓'];
  const targets=new Map();
  const reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;
  let caught=0,missed=0,turn=0,timer;
  function recount(){hud.textContent=caught+' / 12 yakalandı · '+missed+' kaçtı';}
  function caughtLetter(letter){
    const target=targets.get(letter);
    if(!target)return;
    target.remove();targets.delete(letter);caught++;recount();say('Yakalandı · '+letter);
    if(caught===12){clearInterval(timer);document.removeEventListener('keydown',key);finish();}
    else if(reduced)spawn();
  }
  function spawn(){
    if(targets.size>=4)return;
    const available=letters.map((_,i)=>letters[(i+turn)%letters.length]).find(key=>!targets.has(key));
    const node=button(field,(rain?'💧':fruits[turn%4])+' '+available,()=>caughtLetter(available));
    node.style.left=(5+(turn%4)*23)+'%';
    node.style.setProperty('--fall',Math.max(2.2,(rain?4.1:5.3)-caught*.13)+'s');
    node.addEventListener('animationend',()=>{if(!targets.delete(available))return; node.remove();missed++;recount();});
    targets.set(available,node);turn++;
  }
  function key(event){if(!event.ctrlKey&&!event.metaKey&&!event.altKey)caughtLetter(event.key.toLocaleLowerCase('tr'));}
  button(tools,'Yeniden başlat',()=>{for(const target of targets.values())target.remove();targets.clear();caught=0;missed=0;recount();spawn();});
  document.addEventListener('keydown',key);
  recount();spawn();
  if(!reduced)timer=setInterval(spawn,1150);
}
