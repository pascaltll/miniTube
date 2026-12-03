/* 0.53.3: Steam rompía toda su interfaz («An error occurred while rendering», TypeError null.SetFocus en
 CBrowserViewWindowFocusCoordinator.SetBrowserViewFocus) si el contenedor de la vista recibía el foco con la vista ya destruida
 (p. ej. al cerrarse el teclado mientras se recreaba). Se ignora el foco a una vista nula; lo demás queda igual. */
(()=>{try{const w=window.g_WindowFocusCoordinator;if(!w||w.__ytmSafe)return;const f=w.SetBrowserViewFocus,b=w.SetBrowserViewBlurred;
 const nul={SetFocus(){}};w.SetBrowserViewFocus=function(M,D){return f.call(this,M||nul,D)};w.SetBrowserViewBlurred=function(M,D){return b.call(this,M||nul,D)};w.__ytmSafe=1}catch(e){}})();
(()=>{const D=window.DFL,R=window.SP_REACT;if(!D||!R)return JSON.stringify({error:'sin DFL/SP_REACT'});
const w=D.Router&&D.Router.WindowStore&&D.Router.WindowStore.GamepadUIMainWindowInstance;let bc=null;
try{bc=D.findModuleChild(m=>{if(typeof m!=='object')return;for(const p in m){if(typeof m[p]==='function'){const s=m[p].toString();
if(s.includes('displayURLBar')&&s.includes('BExternalTriggeredLoad()'))return m[p];}}});}catch(e){}
window.__bvc=bc;
return JSON.stringify({ventana_principal:!!w,CreateBrowserView:!!(w&&typeof w.CreateBrowserView==='function'),BrowserContainer:typeof bc,
 showModal:typeof D.showModal,ModalRoot:typeof D.ModalRoot,
 teclado_HID:!!(window.SteamClient&&SteamClient.Input&&typeof SteamClient.Input.ControllerKeyboardSetKeyState==='function')});})()