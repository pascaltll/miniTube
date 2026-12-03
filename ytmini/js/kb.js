(()=>{const o=[];const tryit=(n,f)=>{try{const r=f();o.push(n+':'+(r===undefined?'ok':String(r)))}catch(e){o.push(n+': error '+String(e).slice(0,70))}};
/* 0.53: el teclado de Steam escribía en el elemento con foco de Steam, no en la vista de YouTube (nada llegaba a la búsqueda).
 Ahora se abre ligado a la ventana de MiniTube con un onTextEntered propio: Steam llama a esa función con cada tecla
 («a», «Backspace», «Enter»…) y aquí se convierte en la tecla real para la vista (SteamClient.Input, códigos HID). Probado en la Ally. */
const b=window.__bv;const W=window.SteamUIStore&&SteamUIStore.m_WindowStore&&SteamUIStore.m_WindowStore.MainWindowInstance;const M=W&&W.m_VirtualKeyboardManager;
const I=SteamClient.Input;const press=h=>{I.ControllerKeyboardSetKeyState(h,true);I.ControllerKeyboardSetKeyState(h,false)};
const hid=c=>{if(c==='Backspace')return 42;if(c==='Enter')return 40;if(c==='Tab')return 43;if(c==='ArrowLeft')return 80;if(c==='ArrowRight')return 79;if(c==='ArrowUp')return 82;if(c==='ArrowDown')return 81;
 c=String(c).normalize('NFD').replace(/[̀-ͯ]/g,'').toLowerCase();if(c.length!==1)return 0;if(c>='a'&&c<='z')return 4+c.charCodeAt(0)-97;
 if(c>='1'&&c<='9')return 30+c.charCodeAt(0)-49;const t={'0':39,' ':44,'-':45,'=':46,"'":52,',':54,'.':55,'/':56,';':51};return t[c]||0};
window.__bvkbn=0;
tryit('teclado ligado a MiniTube',()=>{if(!M||typeof M.ShowVirtualKeyboard!=='function')throw new Error('sin VirtualKeyboardManager');
 const ref={current:window.__bvwrap||window.__bvmel||null};
 M.ShowVirtualKeyboard(ref,{onTextEntered:(k)=>{window.__bvkbn++;(window.__bvkblog=window.__bvkblog||[]).push([Date.now()%100000,String(k).length>1?String(k):'c',typeof window.ytminiKb]);if(window.__bvkblog.length>30)window.__bvkblog.shift();if(typeof window.ytminiKb==='function'){try{window.ytminiKb(String(k));return}catch(e){}}const h=hid(k);if(h)press(h)},/* 0.53.3: directo a la página por CDP (el foco es de Steam) */
  onKeyboardNavOut:()=>{},onKeyboardFullyVisible:()=>{}},false);
 /* al cerrarse el teclado, el foco vuelve a la vista */
 if(!window.__bvkbw){window.__bvkbw=setInterval(()=>{try{const v=M.IsShowingVirtualKeyboard&&M.IsShowingVirtualKeyboard.Value;if(v)window.__bvkbseen=1;else if(window.__bvkbseen){window.__bvkbseen=0;clearInterval(window.__bvkbw);window.__bvkbw=null;try{window.ytminiKb&&window.ytminiKb('__kbclosed')}catch(e){}b&&b.m_browserView&&b.m_browserView.SetFocus(true)}}catch(e){}},300)}
 return 'visible='+String(M.IsShowingVirtualKeyboard&&M.IsShowingVirtualKeyboard.Value)});
return o.join(' | ')})()
