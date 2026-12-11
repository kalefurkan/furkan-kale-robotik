import { paths } from './missions.js';

const app = document.querySelector('#app');
const all = paths.flatMap(path => path[2]);
const storageKey = 'furkankale-learning-games-v1';
let completed = [];
try {
  const saved = JSON.parse(localStorage.getItem(storageKey));
  if (Array.isArray(saved)) completed = saved.filter(id => all.some(game => game[0] === id));
} catch {}
const game = all.find(item => item[0] === new URLSearchParams(location.search).get('oyun'));
const link = id => '?oyun=' + id;
const shuffle = items => {
  const copy = [...items];
  for (let i = copy.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [copy[i], copy[j]] = [copy[j], copy[i]];
  }
  return copy;
};

const scenery = (icon, theme = '') => `<div class="scenery ${theme}" aria-hidden="true"><span class="actor">${icon}</span></div>`;
const icons = ['🎨','🖌️','🎈','🧩','🐇','🍓','⏳','🍎','🌧️','🐭','🎵','🔤','📡','✍️','⚙️','🧪','🤖','🪐','🧱','🐍','🧭'];
const artwork = item => scenery(icons[all.indexOf(item)], all.indexOf(item) >= 14 ? 'space' : all.indexOf(item) >= 7 ? 'warm' : '');

if (!game) {
  const next = all.find(item => !completed.includes(item[0]));
  app.innerHTML = `<div class="hero"><div><strong>FURKAN KALE / OYUN ATÖLYESİ</strong><h1>Eğitsel Oyunlar</h1><p>Üç öğrenme yolunda 21 oyun. Kaldığın yerden devam et veya ilgini çeken bir görevi seç.</p><p>${completed.length} / ${all.length} görev tamamlandı</p>${next ? `<a class="action primary" href="${link(next[0])}">${completed.length ? 'Devam et' : 'İlk göreve başla'}</a>` : ''}</div>${scenery('<i class="robot-eye"></i>', 'robot-scene')}</div>` +
    paths.map(([title, intro, games]) => `<section><h2>${title}</h2><p>${intro}</p><div class="cards">${games.map((item, index) => { const [id,name] = item; return `<a class="card" href="${link(id)}">${artwork(item)}<div class="card-copy"><small>${completed.includes(id) ? '✓ Tamamlandı' : (index + 1) + '. görev'}</small><strong>${name}</strong></div></a>`; }).join('')}</div></section>`).join('');
} else {
  const [id, title, source, mode, data, extra] = game;
  document.title = title + ' | Eğitsel Oyunlar';
  app.className = 'player';
  app.innerHTML = `<a href="./" class="back">← Öğrenme yolları</a><h1>${title}</h1><div class="arena"><div class="game-banner">${artwork(game)}</div><div id="hud" class="meta"></div><div id="stage"></div><p id="status" class="status" role="status"></p></div>`;
  const stage = document.querySelector('#stage');
  const hud = document.querySelector('#hud');
  const status = document.querySelector('#status');
  const actor = document.querySelector('.game-banner .actor');
  const say = message => { status.textContent = message; };
  function button(parent, label, action, primary = false) {
    const node = document.createElement('button');
    node.type = 'button';
    node.textContent = label;
    if (primary) node.className = 'primary';
    node.onclick = action;
    parent.append(node);
    return node;
  }
  function finish() {
    if (!completed.includes(id)) completed.push(id);
    try { localStorage.setItem(storageKey, JSON.stringify(completed)); } catch {}
    hud.textContent = '✓ Görev tamamlandı';
    say('');
    const next = all[all.indexOf(game) + 1];
    stage.innerHTML = `<h2 tabindex="-1">Tebrikler!</h2><p>${title} görevini bitirdin.</p><div class="toolbar">${next ? `<a class="action primary" href="${link(next[0])}">Sonraki görev</a>` : ''}<a class="action" href="./">Öğrenme yolları</a><a class="action" href="${link(id)}">Tekrar oyna</a></div>`;
    stage.querySelector('h2').focus();
  }
  function board(columns) {
    const node = document.createElement('div');
    node.className = 'board';
    node.style.gridTemplateColumns = 'repeat(' + columns + ',minmax(0,1fr))';
    stage.append(node);
    return node;
  }
  function rounds(items, render) {
    let index = 0;
    function next() {
      if (index === items.length) return finish();
      hud.textContent = (index + 1) + ' / ' + items.length;
      say('');
      stage.innerHTML = '';
      render(items[index], () => { actor.classList.remove('stage-success'); void actor.offsetWidth; actor.classList.add('stage-success'); index++; next(); });
    }
    next();
  }
  function quiz(items) {
    rounds(items, ([question, answer, ...distractors], next) => {
      stage.innerHTML = `<h2>${question}</h2><div class="choices"></div>`;
      const choices = stage.lastElementChild;
      for (const choice of shuffle([answer,...distractors])) {
        const option = button(choices,choice,() => {
          if (choice !== answer) {
            option.className = 'wrong';
            say('Bir kez daha düşün ve başka bir seçenek dene.');
            return;
          }
          choices.querySelectorAll('button').forEach(item => { item.disabled = true; });
          option.className = 'correct';
          say('Doğru cevap · ' + answer);
          button(stage,'Devam et',next,true).focus();
        });
        if (mode === 'color') {
          const palette = {Yeşil:'#429959',Kırmızı:'#d64545',Mor:'#884ed0',Lacivert:'#182361',Sarı:'#ffd243',Turuncu:'#ef852b',Pembe:'#ea72aa',Mavi:'#399bf1'};
          const swatch = document.createElement('span');
          swatch.className = 'swatch';
          swatch.style.background = palette[choice];
          option.prepend(swatch);
        }
      }
      choices.firstElementChild.focus();
    });
  }
  function typing() {
    rounds(data, (word, next) => {
      let target = word;
      let prompt = word;
      if (mode === 'gap') {
        const middle = Math.floor(word.length / 2);
        target = word[middle];
        prompt = word.slice(0,middle) + '＿' + word.slice(middle + 1);
      }
      if (mode === 'scramble') {
        do { prompt = shuffle(word).join(''); } while (prompt === word);
      }
      const instruction = {typing:'Gördüğün metni yaz.',gap:'Eksik harfi yaz.',scramble:'Harfleri sıraya diz ve kelimeyi yaz.'}[mode];
      stage.innerHTML = `<p>${instruction}</p><div class="prompt">${prompt}</div><form><label for="answer">Yanıtın</label><input class="input" id="answer" autocomplete="off" autocapitalize="off" spellcheck="false"><div class="toolbar"></div></form>`;
      const input = stage.querySelector('input');
      function check(event) {
        event.preventDefault();
        const value = input.value.trim().normalize('NFC');
        if (value === target) next();
        else { say('Yazdığını örnekle karşılaştır ve tekrar dene.'); input.focus(); }
      }
      const form = stage.querySelector('form');
      form.onsubmit = check;
      const submit = button(form.lastElementChild,'Kontrol et',null,true);
      submit.type = 'submit';
      const letters = document.createElement('div');
      letters.className = 'toolbar letter-tiles';
      form.append(letters);
      for (const letter of new Set(shuffle([...word]).filter(char => char !== ' '))) {
        button(letters,letter,() => { input.value += letter; });
      }
      if (word.includes(' ')) button(letters,'Boşluk',() => { input.value += ' '; });
      button(letters,'Sil',() => { input.value = input.value.slice(0,-1); });
    });
  }
  function targets() {
    let hits = 0;
    let wave = 0;
    stage.innerHTML = `<h2>${data} hedeflerini yakala</h2><p>${extra} engellerine dokunmadan 8 hedef yakala.</p><div class="scenery flight" aria-label="Hedef alanı"></div>`;
    const field = stage.querySelector('.flight');
    const lanes = [4,28,52,76];
    function spawn() {
      const laneOrder = shuffle(lanes);
      const hazard = button(field,extra,() => {
        hazard.classList.add('wrong');
        say('Bu bir engel. Hedef ' + data);
      });
      hazard.setAttribute('aria-label','Engel');
      const target = button(field,data,() => {
        hits++;
        say('Yakalandı!');
        if (hits === 8) return finish();
        spawn();
        field.querySelector('.flight-target').focus({preventScroll:true});
      });
      target.setAttribute('aria-label','Hedef');
      target.className = 'flight-target' + (id === 'istasyon' ? ' balloon' : '');
      field.replaceChildren(hazard,target);
      for (const [i,node] of [hazard,target].entries()) {
        node.style.left=laneOrder[i]+'%';
        node.style.setProperty('--duration',Math.max(3.5,6-wave/3)+'s');
      }
      target.addEventListener('animationiteration',() => {
        if (!field.contains(document.activeElement)) spawn();
      });
      wave++;
      hud.textContent = hits + ' / 8 hedef';
    }
    spawn();
  }
  function memory() {
    const cards = shuffle(['🍐','🍎','🍓','🍇','🍐','🍎','🍓','🍇']);
    stage.innerHTML = '<h2>Aynı meyveleri eşleştir</h2>';
    const grid = board(4);
    let first = -1, matched = 0, busy = false;
    const tiles = cards.map((fruit,index) => button(grid,'?',() => {
      if (busy || index === first) return;
      reveal(index);
      if (first < 0) { first = index; return; }
      const previous = first;
      first = -1;
      if (cards[previous] === fruit) {
        [previous,index].forEach(i => { tiles[i].disabled = true; tiles[i].className='correct'; });
        matched++;
        hud.textContent = matched + ' / 4 eşleşme';
        if (matched === 4) finish();
        else { say('Eşleşme bulundu.'); tiles.find(tile => !tile.disabled).focus(); }
      } else {
        busy = true;
        say('Farklı meyveler. Konumlarını hatırla.');
        setTimeout(() => { [previous,index].forEach(hide); busy = false; }, 750);
      }
    }));
    function hide(i) { tiles[i].textContent='?'; tiles[i].setAttribute('aria-label','Kapalı kart ' + (i + 1)); }
    function reveal(i) { tiles[i].textContent=cards[i]; tiles[i].setAttribute('aria-label','Açık kart ' + cards[i]); }
    tiles.forEach((_,i)=>hide(i));
    tiles[0].focus();
  }
  function mosaic() {
    const patterns = ['101010101','010111010','100110111'];
    rounds(patterns,(pattern,next) => {
      stage.innerHTML = '<h2>Örneği yeniden oluştur</h2><p>Yeşil kareleri seç. Bir kareye tekrar dokunarak seçimi kaldır.</p>';
      const sample = board(3);
      sample.setAttribute('aria-label','Örnek desen');
      for (const mark of pattern) {
        const cell=document.createElement('span');
        cell.className='cell';
        cell.textContent=mark === '1' ? '🟩' : '·';
        sample.append(cell);
      }
      const grid = board(3);
      const state = Array(9).fill('0');
      state.forEach((_,i) => {
        const tile = button(grid,'·',() => {
          state[i] = state[i] === '1' ? '0' : '1';
          tile.textContent = state[i] === '1' ? '🟩' : '·';
          tile.setAttribute('aria-pressed',state[i] === '1');
        });
        tile.setAttribute('aria-label','Kare ' + (i+1));
        tile.setAttribute('aria-pressed','false');
      });
      button(stage,'Deseni kontrol et',() => state.join('') === pattern ? next() : say('Örnekle kendi desenini kare kare karşılaştır.'),true);
      const tray=button(stage,'🟩 Desen parçası',()=>grid.firstElementChild.focus());
      tray.draggable=true;
      tray.ondragstart=event=>event.dataTransfer.setData('text/plain','desen');
      for (const tile of grid.children) {
        tile.ondragover=event=>event.preventDefault();
        tile.ondrop=event=>{
          event.preventDefault();
          if (event.dataTransfer.getData('text/plain')==='desen' && tile.getAttribute('aria-pressed')==='false') tile.click();
        };
      }
      grid.firstElementChild.focus();
    });
  }
  function drawing() {
    stage.innerHTML = '<h2>Kendi işaretini tasarla</h2><p>Üç çizgiyle bir işaret çiz. Renk değiştir, bir çizgiyi geri al veya çalışmanı tamamla.</p><canvas width="720" height="340" aria-label="Çizim alanı"></canvas><div class="toolbar"><label>Kalem rengi <input type="color" value="#247e68"></label></div>';
    const canvas = stage.querySelector('canvas');
    const context = canvas.getContext('2d');
    const tools = stage.querySelector('.toolbar');
    const strokes = [];
    let current = null;
    function redraw() {
      context.clearRect(0,0,canvas.width,canvas.height);
      for (const {color,points} of strokes) {
        context.strokeStyle=color;
        context.lineWidth=7;
        context.lineCap='round';
        context.lineJoin='round';
        context.beginPath();
        context.moveTo(...points[0]);
        for (const point of points.slice(1)) context.lineTo(...point);
        context.stroke();
      }
      hud.textContent = strokes.filter(line => line.points.length > 1).length + ' / 3 çizgi';
    }
    function point(event) {
      const rect = canvas.getBoundingClientRect();
      return [(event.clientX-rect.left)*canvas.width/rect.width,(event.clientY-rect.top)*canvas.height/rect.height];
    }
    canvas.onpointerdown = event => {
      if (current || event.button !== 0) return;
      canvas.setPointerCapture(event.pointerId);
      current = {color:stage.querySelector('input').value,points:[point(event)],pointer:event.pointerId};
      strokes.push(current);
    };
    canvas.onpointermove = event => {
      if (current?.pointer !== event.pointerId) return;
      current.points.push(point(event));
      redraw();
    };
    canvas.onlostpointercapture = event => { if (current?.pointer === event.pointerId) current = null; };
    button(tools,'Geri al',() => { strokes.pop(); current=null; redraw(); });
    button(tools,'Tamamla',() => strokes.filter(line => line.points.length > 1).length >= 3 ? finish() : say('Çizimini tamamlamak için en az üç çizgi oluştur.'),true);
    redraw();
  }
  function timing() {
    rounds([3,5,7],(seconds,next) => {
      stage.innerHTML = `<h2>${seconds} saniyeyi tahmin et</h2><p>Başlat’a dokun, süreyi içinden say ve Durdur’a dokun.</p><div class="sand-clock" aria-hidden="true"><i></i><i></i></div>`;
      let started;
      const control = button(stage,'Başlat',() => {
        if (started === undefined) {
          started = performance.now();
          stage.querySelector('.sand-clock').classList.add('running');
          control.textContent = 'Durdur';
          say('Süre başladı.');
          return;
        }
        const elapsed = (performance.now() - started) / 1000;
        started = undefined;
        stage.querySelector('.sand-clock').classList.remove('running');
        if (Math.abs(elapsed-seconds) > 1) {
          say(elapsed.toLocaleString('tr',{maximumFractionDigits:1}) + ' saniye geçti. Yeniden dene.');
          control.textContent = 'Başlat';
          return;
        }
        say(elapsed.toLocaleString('tr',{maximumFractionDigits:1}) + ' saniye. Hedefe ulaştın.');
        control.disabled = true;
        button(stage,'Devam et',next,true).focus();
      },true);
      control.focus();
    });
  }
  const directions = [['←',-1,0],['↑',0,-1],['↓',0,1],['→',1,0]];
  function route() {
    const maps = mode === 'snake' ? [
      ['S.a..','.##..','..b..','...c.','....G'],
      ['S..#a','.#...','...#.','b....','.c..G']
    ] : mode === 'loop' ? [
      ['S....','.....','.....','.....','....G'],
      ['S.###','...##','#...#','##...','###.G']
    ] : [
      ['S....','###..','.....','..###','....G'],
      ['S.#..','..#..','.....','.###.','....G'],
      ['S....','.###.','.#...','...#.','....G']
    ];
    const programmed = mode === 'code' || mode === 'loop';
    rounds(maps,(map,next) => {
      let x=0,y=0,finished=false;
      const program=[];
      const fruits=new Set();
      let trail=[[0,0]];
      const goalMessage = mode === 'snake' ? 'Üç meyveyi topla. Büyüyen kuyruğuna ve duvarlara çarpmadan çıkışa ulaş.' : 'Yıldızlı karoya ulaş.';
      stage.innerHTML = `<h2>${programmed ? 'Komutlarını sırala' : 'Güvenli bir yol bul'}</h2><p>${goalMessage}</p>`;
      const grid=board(5);
      grid.setAttribute('aria-label','Görev haritası');
      const controls=document.createElement('div');
      controls.className='toolbar';
      const commands=document.createElement('p');
      stage.append(controls,commands);
      let repeats;
      if (mode === 'loop') {
        stage.querySelector('p').textContent += ' Kısa bir komut dizisi kur ve döngüyle tekrarla.';
        const label=document.createElement('label');
        label.textContent='Komut dizisini tekrarla ';
        repeats=document.createElement('input');
        repeats.type='number';
        repeats.min='1'; repeats.max='5'; repeats.value='1'; repeats.required=true;
        label.append(repeats);
        stage.append(label);
      }
      function reset() { x=0; y=0; fruits.clear(); trail=[[0,0]]; }
      function draw() {
        grid.replaceChildren();
        for (const [row,line] of map.entries()) {
          for (const [col,kind] of [...line].entries()) {
            const cell=document.createElement('span');
            cell.className='cell' + (kind === '#' ? ' wall' : kind === 'G' ? ' goal' : '');
            cell.textContent = x===col && y===row ? (mode === 'snake' ? '🐍' : '◆') : trail.some(([tx,ty])=>tx===col&&ty===row) && mode==='snake' ? '●' : kind === '#' ? '■' : kind === 'G' ? '★' : 'abc'.includes(kind) && !fruits.has(kind) ? {a:'🍎',b:'🍐',c:'🍇'}[kind] : '·';
            grid.append(cell);
          }
        }
        commands.textContent=programmed ? (program.map(move=>move[0]).join(' ') || 'Komut dizisi boş') : mode==='snake' ? fruits.size + ' / 3 meyve' : 'Konum · satır '+(y+1)+', sütun '+(x+1);
      }
      function move([,dx,dy]) {
        const nx=x+dx, ny=y+dy;
        const tile=map[ny]?.[nx];
        const grows='abc'.includes(tile || '#') && !fruits.has(tile);
        const body=grows ? trail : trail.slice(0,-1);
        if (!tile || tile==='#' || (mode==='snake' && body.some(([tx,ty])=>tx===nx&&ty===ny))) {
          say('Bu hamle kapalı. ' + (programmed ? 'Komut dizisini düzenle.' : 'Başka bir yön seç.'));
          return false;
        }
        x=nx; y=ny;
        if (grows) fruits.add(tile);
        trail.unshift([x,y]);
        if (!grows) trail.pop();
        draw();
        if (tile === 'G' && (mode!=='snake' || fruits.size===3) && (mode!=='loop' || Number(repeats.value)>1)) {
          finished=true;
          controls.querySelectorAll('button').forEach(control=>{control.disabled=true;});
          button(stage,'Devam et',next,true).focus();
          say('Hedefe ulaştın.');
          return false;
        }
        if (tile === 'G') say(mode === 'loop' ? 'Hedef için bir komut dizisini en az iki kez tekrarla.' : 'Önce üç meyveyi de topla.');
        return true;
      }
      for (const direction of directions) button(controls,direction[0],() => {
        say('');
        if (!programmed) move(direction);
        else if (program.length < 24) { program.push(direction); draw(); }
        else say('Dizi en fazla 24 komut alır.');
      }).setAttribute('aria-label',{'←':'Sol','↑':'Yukarı','↓':'Aşağı','→':'Sağ'}[direction[0]]);
      if (programmed) {
        button(controls,'Son komutu sil',()=>{program.pop(); draw();});
        button(controls,'Çalıştır',async()=>{
          if (!program.length) return say('Önce bir komut ekle.');
          if (repeats && (!repeats.reportValidity() || Number(repeats.value) < 2)) return say('Tekrar sayısını 2 ile 5 arasında seç.');
          reset(); draw(); say('');
          const sequence = Array.from({length:Number(repeats?.value ?? 1)},()=>program).flat();
          const buttons = [...controls.querySelectorAll('button')];
          buttons.forEach(control=>{control.disabled=true;});
          for (const [step,direction] of sequence.entries()) {
            commands.textContent = 'Komut ' + (step+1) + ' / ' + sequence.length + ' · ' + direction[0];
            if (!matchMedia('(prefers-reduced-motion: reduce)').matches) await new Promise(resolve=>setTimeout(resolve,240));
            if (!move(direction)) {
              if (!finished) buttons.forEach(control=>{control.disabled=false;});
              return;
            }
          }
          buttons.forEach(control=>{control.disabled=false;});
          say('Dizi bitti. Yıldıza ulaşmak için komutlarını gözden geçir.');
        },true);
      } else {
        button(controls,'Baştan başla',()=>{reset();draw();say('');});
        stage.onkeydown=event=>{
          const index=['ArrowLeft','ArrowUp','ArrowDown','ArrowRight'].indexOf(event.key);
          if (!finished && index>=0) {event.preventDefault(); say(''); move(directions[index]);}
        };
      }
      draw();
      controls.firstElementChild.focus();
    });
  }
  const modes = {
    color:()=>quiz([
      ['Yosun yeşiline en yakın renk hangisi?','Yeşil','Kırmızı','Mor'],
      ['Gece gökyüzüne en yakın renk hangisi?','Lacivert','Sarı','Turuncu'],
      ['Limon kabuğuna en yakın renk hangisi?','Sarı','Pembe','Mavi']
    ]),
    math:()=>quiz([
      ['Tamir için 8 parçan vardı. 7 daha buldun. Kaç parçan oldu?','15','14','16'],
      ['Dört kutunun her birinde üç pil var. Kaç pil var?','12','7','16'],
      ['İstasyona 2 + 3 × 4 enerji birimi gerekiyor. Kaç birim?','14','20','24']
    ]),
    quiz:()=>quiz(data), draw:drawing, target:targets, match:memory, mosaic,
    time:timing, typing, gap:typing, scramble:typing, maze:route, code:route, loop:route, snake:route
  };
  modes[mode]();
}
