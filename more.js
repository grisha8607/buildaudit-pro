const token='__TOKEN__'
async function call(url,obj={}){
 let res=await fetch('/'+url,{method:'POST',headers:{'X-Local':token},body:obj instanceof ArrayBuffer?obj:JSON.stringify(obj)})
 if(!res.ok)throw Error((await res.json()).error||'Server')
 return ['xlsx','pdf'].includes(url)?res.blob():res.json()
}
window.onunhandledrejection=e=>alert(e.reason.message)
async function save(){
 let p=P(),id=await call('save',{...p,issues:undefined})
 popup('<h2>✓ '+t('Версия сохранена','Saved version')+' #'+id+'</h2><p>'+esc(p.name)+'</p>')
}
async function archive(){
 let all=await call('list')
 popup('<h2>'+t('Версии','Versions')+'</h2>'+(all.length?all.map(([id,date,n])=>`<p><b>#${id} · ${esc(n)}</b><br><small>${date} UTC</small><br><button onclick="restore(${id},false)">${t('Открыть','Open')}</button> <button onclick="restore(${id},true)">${t('Сравнить','Compare')}</button></p>`).join(''):'<p>'+t('Нажмите «Сохранить», чтобы создать версию.','Save a version first.')+'</p>'))
}
async function restore(id,compareMode){
 let p=await call('open',id)
 mode=compareMode?'compare':'new';p.name=p.name.replace(/ #\d+$/,'')+' #'+id;accept(audit(p))
}
function decorate(){
 let p=P()
 $('app').querySelector('.bar').insertAdjacentHTML('beforeend',`<button onclick="save()">${t('Сохранить','Save')}</button><button onclick="archive()">${t('Версии','Versions')}</button>`)
 let f=document.querySelector('footer')
 f.insertAdjacentHTML('afterbegin',`<div class=bar><b>${p.scan?.sheets||0} ${t('листов','sheets')} · ${p.scan?.count||0} ${t('формул просмотрено','formulas screened')}</b><span>${t('Проверка ссылок и сохранённых ошибок без пересчёта','Reference and cached error screening without recalculation')}</span></div>`)
 if(page===4){
 let bar=document.querySelector('section.no')
 bar.innerHTML='<button class=primary onclick="exportFile(\'xlsx\')">↓ XLSX</button><button onclick="exportFile(\'pdf\')">↓ PDF</button><button onclick="brief()">'+t('Заключение Ollama','Ollama review')+'</button>'
 }
 if(!page){
 let root=$('plan')?.parentNode
 if(!root){root=document.createElement('section');document.querySelector('.split').after(root)}
 root.insertAdjacentHTML('beforeend',`<div class="bar mini" style="margin-top:12px"><button class=primary onclick="scene()">3D · ${t('Открыть','Open')}</button><button onclick="$('glb').click()">＋ GLB</button><input id=glb hidden type=file accept=".glb" onchange="if(this.files[0])scene(this.files[0])"></div>`)
 }
}
async function brief(){
 let p=P();popup('<h2>Ollama · Qwen 3B</h2><pre id=briefText>…</pre>')
 let a=$('briefText')
 try{let res=await call('ai',{prompt:t('Дай краткое заключение по смете на русском. Укажи ограничения. Не придумывай факты. Первые 15 замечаний.','Briefly review the estimate in English. State limitations. Do not invent facts. First 15 findings.')+JSON.stringify([p.cur,p.total,p.issues.length,p.issues.slice(0,15).map(i=>[reason(i),i.r.sheet,i.r.n,i.r.name,i.d])])});a.textContent=res.response}catch{a.textContent=t('Проверьте Ollama и qwen2.5:3b','Check Ollama and qwen2.5:3b')}
}
function paired(){
 let m=new Map()
 for(let [j,p] of [P(),other].entries())for(let r of p.rows.filter(x=>!p.parts||x.sheet==='BOQ')){
 let key=[r.name,r.zone||'',r.unit].join('|').toLowerCase().replace(/\s+/g,' ').trim()
 if(!m.has(key))m.set(key,[[],[]]);m.get(key)[j].push(r)}
 return [t(['Зона','Ед.','Позиция','Объём A','Объём B','Цена A','Цена B','Σ A','Σ B','B − A'],['Zone','Unit','Item','Qty A','Qty B','Rate A','Rate B','Σ A','Σ B','B − A']),...[...m.values()].map(([a,b])=>{
 let r=a[0]||b[0],x=a.length===1?a[0]:{},y=b.length===1?b[0]:{}
 return [r.zone,r.unit,r.name,x.q,y.q,x.rate,y.rate,a.length>1?'×'+a.length:x.total,b.length>1?'×'+b.length:y.total,num(y.total)&&num(x.total)?round(y.total-x.total):null]})]
}
async function exportFile(ext){
 let p=P(),date=new Date().toISOString().slice(0,10),tables=[
 ['Summary',[['Currency','Total','Source','Rows','Issues','Formulas'],[p.cur,p.total,p.source,p.rows.length,p.issues.length,p.scan.count]]],
 ['Issues',[['Sheet','Cell / row','Description','Finding','Delta','Reference'],...p.issues.map(i=>[i.r.sheet,i.r.n,i.r.name,reason(i),i.d,i.extra])]],
 ['Items',[['Sheet','Row','Item','Unit','Qty','Rate','Amount','Zone'],...p.rows.map(r=>[r.sheet,r.n,r.name,r.unit,r.q,r.rate,r.total,r.zone])]]]
 if(other)tables.push(['Bids',[['A','B','Source B'],[p.name,other.name,other.source]]],['Comparison',paired()])
 let blob=await call(ext,{tables,date,title:p.name+' · '+t('Аудит по сохранённым данным Excel','Audit of saved Excel values')})
 let a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download='BuildAudit-'+date+'.'+ext;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),30000)
}
function attach(p){p.scan=pendingScan;return audit(p)}
function moreRows(rows,m,sheet){
 let head=+$('head').value,base=pending[sheet][head-1]
 const number=v=>num(v)?v:v!=null&&String(v).trim()?Number(String(v).replace(/\s/g,'').replace(',','.')):null
 for(let [s,data] of Object.entries(pending)){
 if(s===sheet||!$('multi').checked||!m.every(j=>j<0||data[head-1]?.[j]===base[j]))continue
 data.forEach((r,i)=>{let [name,unit,q,rate,total,zone]=m.map(j=>r[j])
 if(i<head||!name||/^(итого|всего|total|subtotal|grand total)/i.test(name))return
 rows.push({sheet:s,n:i+1,name,unit,q:number(q),rate:number(rate),total:number(total),zone})})
 }
}
let pendingScan
async function scene(file){
 if(!file&&!P().rooms.length)return $('glb').click()
 const dlg=$('modal');dlg.style.width='min(1140px,96%)'
 popup(`<h2>${esc(file?.name||P().name)}</h2><p id=hint>${t('Вращение мышью · Колесо для масштаба · Выберите элемент','Drag to orbit · Scroll to zoom · Pick an element')}</p><div id=view style="height:62vh;background:#ecf0ef;border-radius:12px;overflow:hidden"></div><div class="bar mini" id=layers></div>`)
 let renderer,controls,world
 dlg.onclose=()=>{dlg.style.width='';dlg.onclose=null;controls?.dispose();world?.traverse(o=>{o.geometry?.dispose();for(let m of [].concat(o.material||[])){for(let v of Object.values(m))if(v?.isTexture)v.dispose();m.dispose()}});renderer?.dispose();renderer?.forceContextLoss()}
 try{
 const T=await import('three'),{OrbitControls}=await import('/vendor/OrbitControls.js')
 const view=$('view'),w=view.clientWidth,h=view.clientHeight,p=P()
 world=new T.Scene();renderer=new T.WebGLRenderer({antialias:true,alpha:true})
 renderer.setPixelRatio(Math.min(2,devicePixelRatio));renderer.setSize(w,h);view.appendChild(renderer.domElement)
 let camera=new T.PerspectiveCamera(36,w/h,.01,10000)
 controls=new OrbitControls(camera,renderer.domElement)
 const light=new T.DirectionalLight(0xfff3e5,2.1);light.position.set(-5,12,6);world.add(light,new T.HemisphereLight(0xffffff,0xc0caca,1.9))
 let model=new T.Group();world.add(model)
 if(file){
 if(file.size>50000000)throw Error('50 MB')
 let data=await file.arrayBuffer(),dv=new DataView(data)
 if(dv.getUint32(0,true)!==0x46546c67)throw Error('GLB')
 let json=JSON.parse(new TextDecoder().decode(new Uint8Array(data,20,dv.getUint32(12,true))))
 if([...(json.buffers||[]),...(json.images||[])].some(x=>x.uri&&!x.uri.startsWith('data:')))throw Error('Embedded GLB assets only')
 let {GLTFLoader}=await import('/vendor/GLTFLoader.js')
 model.add((await new GLTFLoader().parseAsync(data,'')).scene)
 }else{
 let u=p.cur==='EUR'?1:3.28
 for(let r of p.rooms.filter(x=>x.l===floor)){
 let x=r.x,z=r.y,a=r.w,b=r.d,id=r.id,line=p.rows.find(l=>l.sheet==='BOQ'&&String(l.name).startsWith(r.finish+' ')),bad=line&&p.issues.some(i=>i.r===line||i.r.ref===line.n)
 function box(dx,dz,y,width,depth,height,color,layer){
 let o=new T.Mesh(new T.BoxGeometry(width,height,depth),new T.MeshStandardMaterial({color,roughness:.78}))
 o.position.set(x+dx+width/2,y+height/2,z+dz+depth/2)
 o.name=id+' · '+r.name+' / '+layer;o.userData={layer,id,cost:layer==='Floor'&&line?.q?line.total*r.a/line.q:null}
 model.add(o)}
 let wet=id.startsWith('B'),guest=r.name==='Guest bay',col=bad?0xe67055:wet?0x9ebdc3:0xd9c4a8
 if(guest){box(2,0,-.12,4,6,.12,col,'Floor');box(0,z?2:0,-.12,2,4,.12,col,'Floor')}
 else box(0,0,-.12*u,a,b,.12*u,col,'Floor')
 let d=.09*u,H=2.7*u
 box(0,0,0,d,b,H,0xe6e1d8,'Wall')
 box(0,0,0,a*.6,d,H,0xf5f2ea,'Wall')
 box(a*.6,0,0,u*.8,d,2.1*u,0xa37e59,'Door')
 box(a*.6+u*.8,0,0,Math.max(d,a*.4-u*.8),d,H,0xf5f2ea,'Wall')
 if(z+b===(u===1?14:52))box(0,b-d,0,a,d,1*u,0xeae8df,'Wall')
 if(x+a===(u===1?30:58))box(a-d,0,0,d,b,H,0xe9e5db,'Wall')
 if(guest){
 let Z=z?3:.45
 box(3,Z,0,2,2.5,.45,0xfaf8f1,'Furniture')
 box(3,Z+.7,.45,2,1.8,.08,0x6d9892,'Furniture')
 for(let j=0;j<2;j++)box(3.1+j,Z+.1,.45,.8,.45,.16,0xffffff,'Furniture')
 }else if(b>u*3&&a>=3*u)box(.8*u,1.5*u,0,1.7*u,.9*u,.8*u,0xa78161,'Furniture')
 }
 }
 const bounds=new T.Box3().setFromObject(model),center=bounds.getCenter(new T.Vector3()),radius=bounds.getSize(new T.Vector3()).length()
 if(!radius)throw Error('Empty model')
 model.position.sub(center);model.scale.setScalar(30/radius);model.position.multiplyScalar(30/radius)
 camera.position.set(6,24,28);controls.update()
 function paint(){renderer.render(world,camera)}
 controls.addEventListener('change',paint);paint()
 if(!file)for(let [k,label] of Object.entries({Wall:t('Стены','Walls'),Door:t('Двери','Doors'),Furniture:t('Мебель','Furniture')})){
 let btn=document.createElement('button');btn.textContent=label;btn.className='active';btn.onclick=()=>{btn.classList.toggle('active');model.children.filter(o=>o.userData.layer===k).forEach(o=>o.visible=!o.visible);paint()};$('layers').append(btn)}
 let start,hit,original
 renderer.domElement.addEventListener('pointerdown',e=>start=[e.clientX,e.clientY])
 renderer.domElement.addEventListener('pointerup',e=>{
 if(!start||Math.hypot(e.clientX-start[0],e.clientY-start[1])>5)return
 let ray=new T.Raycaster(),rect=renderer.domElement.getBoundingClientRect()
 ray.setFromCamera(new T.Vector2((e.clientX-rect.left)/rect.width*2-1,1-(e.clientY-rect.top)/rect.height*2),camera)
 let o=ray.intersectObject(model,true).find(i=>i.object.visible&&i.object.isMesh)?.object
 if(!o)return
 if(hit)hit.material=original
 hit=o;original=o.material;o.material=new T.MeshBasicMaterial({color:0x11a397})
 $('hint').textContent=(o.name||o.parent.name||'Mesh')+' · '+(num(o.userData.cost)&&!file?t('Доля пола ','Floor allocation ')+money(o.userData.cost):t('Нет отдельной цены','No separate rate'))
 if(!file){sel=o.userData.id;draw()}paint()})
 }catch(e){$('hint').textContent=e.message}
}
