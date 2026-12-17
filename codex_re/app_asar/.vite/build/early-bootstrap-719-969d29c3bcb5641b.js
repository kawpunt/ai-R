"use strict";exports.ids=[719],exports.modules={80780(e,t,a){let r,n,i,s;var o=a(4482),l=a(47555);a(78335),a(30109),"function"==typeof SuppressedError&&SuppressedError,new WeakMap,new WeakSet;var c=a(95398),p=a(37119);function u(){try{return"1"===(0,c.execFileSync)("/usr/sbin/sysctl",["-in","sysctl.proc_translated"],{encoding:"utf8",env:l.Nx(process.env),stdio:["ignore","pipe","ignore"]}).trim()}catch{return!1}}async function d(){try{return p.F()}catch{try{return await p.L.load("")}catch{return p.L.createDefault()}}}var f=a(26395),g=a(52604),m=a(65734),h=a(36572),w=a(96858),y=a(34650),b=a(90871),v=a(18705),k=a(89477),S=a(86697),x=a.n(S),I=a(68543),E=a(37418),F=a(40893),A=a(21832);let P="ChatGPT.app",_=["com.openai.chat-sparkle-updater","com.openai.chat-sparkle-progress"];function C(e,{applicationsDirectory:t="/Applications",hasExpectedOpenAISignature:a=M,stopLegacyUpdater:r=D}={}){if(S.basename(e)!==P)return{status:"not-needed"};let n=S.join(t,P),i=S.join(t,"ChatGPT Classic.app");try{let t=k.lstatSync(n,{throwIfNoEntry:!1});if(null==t)return{status:"not-needed"};if(!t.isDirectory()||!a(e,"com.openai.codex"))return{status:"blocked"};if(a(n,"com.openai.codex"))return{status:"not-needed"};if(!a(n,"com.openai.chat")||null!=k.lstatSync(i,{throwIfNoEntry:!1})||!r()||!a(n,"com.openai.chat"))return{status:"blocked"};k.renameSync(n,i)}catch(e){return l.qj().warning("Failed to relocate legacy ChatGPT app",{safe:{errorType:e instanceof Error?e.name:typeof e}}),{status:"blocked"}}return{status:"relocated",restore:()=>{try{if(null!=k.lstatSync(n,{throwIfNoEntry:!1})||null==k.lstatSync(i,{throwIfNoEntry:!1}))return;k.renameSync(i,n)}catch(e){l.qj().warning("Failed to restore legacy ChatGPT app",{safe:{errorType:e instanceof Error?e.name:typeof e}})}}}}function D(){if("function"!=typeof process.getuid)return!1;let e=`gui/${process.getuid()}`,t=(0,c.spawnSync)("/bin/launchctl",["print",e],{stdio:"ignore"});if(null!=t.error||0!==t.status)return!1;for(let t of _){let a=`${e}/${t}`,r=(0,c.spawnSync)("/bin/launchctl",["print",a],{stdio:"ignore"});if(null!=r.error||null==r.status)return!1;if(0!==r.status)continue;let n=(0,c.spawnSync)("/bin/launchctl",["bootout",a],{stdio:"ignore"});if(null!=n.error||0!==n.status)return!1}return!0}function M(e,t){try{return(0,c.execFileSync)("/usr/bin/codesign",["--verify","--deep","--strict",`-R=identifier "${t}" and anchor apple generic and certificate leaf[subject.OU] = "2DC432GLL2"`,e],{stdio:"ignore"}),!0}catch{return!1}}let q=(0,E.promisify)(c.execFile),N=F.VM({images:F.he(F.VM({"image-path":F.Pe().optional(),"system-entities":F.he(F.VM({"mount-point":F.Pe().optional()}).loose()).optional()}).loose()).optional()}).loose(),T=F.VM({sourceDmgPath:F.Pe()}).loose();function O(e){if(!("moveToApplicationsFolder"in o.app))return"unavailable";o.app.releaseSingleInstanceLock(),e();try{let e=o.app.moveToApplicationsFolder();return e||o.app.requestSingleInstanceLock(),e?"moved":"canceled"}catch(e){throw o.app.requestSingleInstanceLock(),e}}function j(){try{return k.accessSync("/Applications",k.constants.W_OK),!0}catch{return!1}}async function L(e){if(!J(process.execPath,e))return null;let t=S.join("/Applications",S.basename(e)),a=S.join("/Applications",`.${S.basename(e)}.codex-installing-${process.pid}`);try{return k.rmSync(a,{force:!0,recursive:!0}),await q("/usr/bin/ditto",[e,a]),k.existsSync(t)&&await o.shell.trashItem(t),k.renameSync(a,t),t}catch(e){return function(e){try{k.rmSync(e,{force:!0,recursive:!0})}catch(e){l.qj().warning("Failed to remove staging app bundle",{safe:{errorType:e instanceof Error?e.name:typeof e}})}}(a),l.qj().warning("Failed to copy app bundle to Applications folder",{safe:{errorType:e instanceof Error?e.name:typeof e}}),null}}async function W(e){try{return o.app.releaseSingleInstanceLock(),await q("/usr/bin/open",["-n",e]),!0}catch(e){return l.qj().warning("Failed to launch installed app bundle",{safe:{errorType:e instanceof Error?e.name:typeof e}}),!1}}async function R(){let e,t=!1,a=new o.BrowserWindow({width:420,height:176,resizable:!1,maximizable:!1,fullscreenable:!1,closable:!1,show:!1,title:`Installing ${o.app.getName()}`,webPreferences:{contextIsolation:!0,nodeIntegration:!1,sandbox:!0,spellcheck:!1,devTools:!1}}),r=()=>{t=!0,a.setClosable(!0)};return a.setMenuBarVisibility(!1),a.on("close",e=>{t||e.preventDefault()}),a.on("closed",()=>{t&&o.app.quit()}),a.webContents.setWindowOpenHandler(()=>({action:"deny"})),a.webContents.on("will-navigate",e=>{e.preventDefault()}),await a.loadURL(`data:text/html;charset=utf-8,${encodeURIComponent((e=JSON.stringify(o.app.getName()),`<!doctype html>
<html>
<head>
  <meta charset="utf-8">
  <style>
    :root {
      color-scheme: light dark;
      --accent: #0a84ff;
      --background: #f5f5f7;
      --foreground: #1d1d1f;
      --muted: #6e6e73;
      --track: rgba(0, 0, 0, 0.12);
    }

    @media (prefers-color-scheme: dark) {
      :root {
        --background: #1e1e1e;
        --foreground: #f5f5f7;
        --muted: #a1a1a6;
        --track: rgba(255, 255, 255, 0.18);
      }
    }

    * {
      box-sizing: border-box;
    }

    body {
      margin: 0;
      min-height: 100vh;
      display: flex;
      align-items: center;
      background: var(--background);
      color: var(--foreground);
      font-family: -apple-system, BlinkMacSystemFont, "SF Pro Text", sans-serif;
    }

    main {
      width: 100%;
      padding: 28px 32px;
    }

    h1 {
      margin: 0;
      font-size: 17px;
      font-weight: 600;
      letter-spacing: 0;
    }

    p {
      margin: 8px 0 0;
      color: var(--muted);
      font-size: 13px;
      line-height: 1.45;
    }

    .progress {
      margin-top: 22px;
      height: 4px;
      overflow: hidden;
      border-radius: 999px;
      background: var(--track);
    }

    .progress::before {
      content: "";
      display: block;
      width: 45%;
      height: 100%;
      border-radius: inherit;
      background: var(--accent);
      animation: progress 1.1s linear infinite;
    }

    body[data-status="failed"] .progress {
      display: none;
    }

    @keyframes progress {
      0% {
        transform: translateX(-110%);
      }
      100% {
        transform: translateX(245%);
      }
    }
  </style>
</head>
<body data-status="installing">
  <main>
    <div id="installer-status" role="status" aria-live="polite" aria-atomic="true">
      <h1 id="title"></h1>
      <p id="detail"></p>
    </div>
    <div class="progress" role="progressbar" aria-label="Installation progress"></div>
  </main>
  <script>
    const appName = ${e};
    const statuses = {
      installing: {
        title: "Installing " + appName,
        detail: "Moving " + appName + " to Applications\u{2026}"
      },
      failed: {
        title: "Couldn't install " + appName,
        detail: "Close this window and double-click " + appName + " again to retry, or drag it to Applications if the move keeps failing"
      },
      openFailed: {
        title: appName + " is installed",
        detail: "Open " + appName + " from the Applications folder to finish setup"
      },
      opening: {
        title: "Opening " + appName,
        detail: "Launching " + appName + " from Applications\u{2026}"
      }
    };

    window.setInstallerStatus = (status) => {
      const nextStatus = statuses[status] ?? statuses.failed;
      const liveRegion = document.getElementById("installer-status");
      const isFailure = status === "failed" || status === "openFailed";
      liveRegion.setAttribute("role", isFailure ? "alert" : "status");
      liveRegion.setAttribute("aria-live", isFailure ? "assertive" : "polite");
      document.body.dataset.status = status;
      document.getElementById("title").textContent = nextStatus.title;
      document.getElementById("detail").textContent = nextStatus.detail;
    };

    window.addEventListener("load", () => {
      window.requestAnimationFrame(() => window.setInstallerStatus("installing"));
    });
  <\/script>
</body>
</html>`))}`),a.isDestroyed()||(function(e){let t=o.screen.getCursorScreenPoint(),{workArea:a}=o.screen.getDisplayNearestPoint(t),{width:r,height:n}=e.getBounds(),i=a.x+Math.max(0,a.width-r),s=a.y+Math.max(0,a.height-n),l=Math.min(i,Math.max(a.x,Math.round(t.x-r/2))),c=Math.min(s,Math.max(a.y,Math.round(t.y-n/2)));e.setPosition(l,c,!1)}(a),a.show(),a.focus()),{allowClose:r,setStatus:async e=>{a.isDestroyed()||(r(),await a.webContents.executeJavaScript(`window.setInstallerStatus(${JSON.stringify(e)})`))}}}function B(){let e=V();if(!k.existsSync(e))return null;try{return T.parse(JSON.parse(k.readFileSync(e,"utf8"))).sourceDmgPath}catch(e){return l.qj().warning("Failed to read pending app source DMG cleanup",{safe:{errorType:e instanceof Error?e.name:typeof e}}),null}}function G(e){let t=V();k.mkdirSync(S.dirname(t),{recursive:!0}),k.writeFileSync(t,`${JSON.stringify({sourceDmgPath:e})}
`,"utf8")}function U(){k.rmSync(V(),{force:!0})}function V(){return S.join(o.app.getPath("userData"),"pending-source-dmg-cleanup.json")}function $(){let e=A.b();return e.startsWith("/Volumes/")?function(e,t){let a=null,r="";for(let n of t)if(".dmg"===S.extname(n.imagePath).toLowerCase())for(let t of n.mountPoints)J(e,t)&&t.length>r.length&&(a=n,r=t);return a?.imagePath??null}(e,X()):null}function X(){let e=(0,c.execFileSync)("/usr/bin/hdiutil",["info","-plist"]),t=(0,c.execFileSync)("/usr/bin/plutil",["-convert","json","-o","-","-"],{encoding:"utf8",input:e});return(N.parse(JSON.parse(t)).images??[]).flatMap(e=>{if(null==e["image-path"])return[];let t=(e["system-entities"]??[]).flatMap(e=>null==e["mount-point"]?[]:[e["mount-point"]]);return 0===t.length?[]:[{imagePath:e["image-path"],mountPoints:t}]})}function z(e){for(let t of X())if(S.resolve(t.imagePath)===S.resolve(e)){for(let e of t.mountPoints)if(!function(e){try{return(0,c.execFileSync)("/usr/bin/hdiutil",["detach",e]),!0}catch{return!1}}(e))return!1}return!0}function J(e,t){let a=S.relative(t,e);return""===a||!!a&&!a.startsWith("..")&&!S.isAbsolute(a)}var K=a(8892),H=a(44035),Q=a(30280),Y=(a(42419),a(149)),Z=a(74220),ee=a(40767),et=a(62263),ea=a(49424),er=a(12842),en=a(77445),ei=a(24676),es=a(70484);let eo={"install-update":"Install Update","check-for-updates":"Check for Updates",quit:"Quit"};if(null!=process.versions.electron&&"function"!=typeof o.app.showTaskManager)throw Error("Codex requires the Owl app shell; stock Electron is no longer supported.");let el="darwin"===process.platform,{buildFlavor:ec,distributionFlavor:ep,sqliteMigrationProvenance:eu}=(r=o.app.isPackaged?K.c():K.C,n=m.x.resolve(r),i="win32"===process.platform?m.x.getWindowsDistributionFlavor(n,r("codexWindowsPackageIdentity")):n,s={appVersion:o.app.getVersion(),buildFlavor:n,buildCommit:process.env.CODEX_BUILD_COMMIT?.trim()||r("codexBuildCommit")},{buildFlavor:n,distributionFlavor:i,sqliteMigrationProvenance:s});Q.K(),ee.p(),o.app.setName(H.V(ep)),o.app.setPath("userData",b.F({appDataPath:o.app.getPath("appData"),buildFlavor:ep,env:process.env})),"win32"===process.platform&&(delete process.env.CODEX_WINDOWS_REGISTERED_CORE,delete process.env.CODEX_WINDOWS_SANDBOX_PACKAGE_FAMILY,o.app.setAppUserModelId(h.m(ep)));let ed=w.H({isMacOS:el,isPackaged:o.app.isPackaged,hasExplicitUserDataPath:!!process.env.CODEX_ELECTRON_USER_DATA_PATH?.trim()}),ef=o.app.isPackaged&&!ed,eg=ea.Y();if(!ed||o.app.requestSingleInstanceLock({startupTask:"startup-task"===eg})){let e=g.q(ec);e.windowsActivation=eg,ed&&o.app.on("second-instance",(t,a,r,n)=>{"object"==typeof n&&null!=n&&"startupTask"in n&&!0===n.startupTask||e.queueSecondInstanceArgs(a)}),o.app.whenReady().then(async()=>{if(ef&&await y.c(process.argv,v.$))return void o.app.exit(0);f.r();let{desktopSentry:t,appUpdates:r}=e;if(await et.g(ec),!await async function({appName:e,environment:t,readProcessTranslated:a=u,loadNativeIntl:r=d,showMessageBox:n=e=>o.dialog.showMessageBox(e)}){if(!function(e,t=u){return!!e.isPackaged&&"darwin"===e.platform&&"x64"===e.arch&&t()}(t,a))return!0;try{let t=await r(),a=await n({type:"warning",buttons:[t.formatMessage({messageId:"desktop.intelLaunchWarning.quit",defaultMessage:"Quit"}),t.formatMessage({messageId:"desktop.intelLaunchWarning.continue",defaultMessage:"Continue Anyway"})],defaultId:0,cancelId:0,noLink:!0,message:t.formatMessage({messageId:"desktop.intelLaunchWarning.message",defaultMessage:"{appName} is running the Intel build on an Apple Silicon Mac",values:{appName:e}}),detail:t.formatMessage({messageId:"desktop.intelLaunchWarning.detail",defaultMessage:"This build works through Rosetta, but the Apple Silicon build launches faster and performs better. Quit now to install the Apple Silicon build, or continue with the Intel build"})});return 1===a.response}catch(e){return l.qj().warning("Failed to show Intel-on-Apple-Silicon launch warning",{safe:{errorName:e instanceof Error?e.name:null}}),!0}}({appName:o.app.getName(),environment:{arch:process.arch,isPackaged:o.app.isPackaged,platform:process.platform}}))return void o.app.quit();if(await async function({clearPendingSourceDmgPath:e=U,copyAppBundleToApplicationsFolder:t=L,detachSourceDmg:a=z,getCurrentAppBundlePath:r=A.b,getPendingSourceDmgPath:n=B,getSourceDmgPath:i=$,isApplicationsFolderWritable:s=j,isPackaged:c=o.app.isPackaged,openInstalledAppBundle:p=W,platform:u=process.platform,quitCurrentApp:d=()=>o.app.quit(),relocateLegacyChatGPTApp:f=C,setPendingSourceDmgPath:g=G,showInstallerWindow:m=R,sourceDmgExists:h=k.existsSync,trashItem:w=e=>o.shell.trashItem(e),isInApplicationsFolder:y=()=>(function({getCurrentAppBundlePath:e}){try{if("isInApplicationsFolder"in o.app)return o.app.isInApplicationsFolder()}catch(e){l.qj().warning("Failed to check app Applications folder status",{safe:{errorType:e instanceof Error?e.name:typeof e}})}try{return J(e(),"/Applications")}catch{return!1}})({getCurrentAppBundlePath:r}),moveAppBundleToApplicationsFolder:b=O}={}){if("darwin"!==u||!c)return!1;if(y())return await async function({clearPendingSourceDmgPath:e,detachSourceDmg:t,getPendingSourceDmgPath:a,sourceDmgExists:r,trashItem:n}){let i=a();null==i||await async function({detachSourceDmg:e,sourceDmgExists:t,sourceDmgPath:a,trashItem:r}){if(!t(a))return!0;let n=!1;for(let t=1;t<=25;t+=1){try{if(e(a)){n=!0;break}}catch{}t<25&&await (0,I.setTimeout)(250)}if(!n)return l.qj().warning("Failed to detach app source DMG after retries"),!1;try{return await r(a),!0}catch(e){return l.qj().warning("Failed to move app source DMG to Trash",{safe:{errorType:e instanceof Error?e.name:typeof e}}),!1}}({detachSourceDmg:t,sourceDmgExists:r,sourceDmgPath:i,trashItem:n})&&e()}({clearPendingSourceDmgPath:e,detachSourceDmg:a,getPendingSourceDmgPath:n,sourceDmgExists:h,trashItem:w}),!1;let v=function(e){try{return e()}catch(e){return l.qj().warning("Failed to find app source DMG",{safe:{errorType:e instanceof Error?e.name:typeof e}}),null}}(i);if(null==v)return!1;let S=await m();!function({setPendingSourceDmgPath:e,sourceDmgPath:t}){try{e(t)}catch(e){l.qj().warning("Failed to remember app source DMG for cleanup",{safe:{errorType:e instanceof Error?e.name:typeof e}})}}({setPendingSourceDmgPath:g,sourceDmgPath:v});let x=null;try{let a=r(),n=f(a);switch(n.status){case"blocked":return e(),await S.setStatus("failed"),!0;case"not-needed":break;case"relocated":x=n.restore}switch(b(S.allowClose)){case"moved":return x=null,!0;case"canceled":return e(),await S.setStatus("failed"),!0}if(!s())return e(),await S.setStatus("failed"),!0;let i=await t(a);if(null==i)return e(),await S.setStatus("failed"),!0;if(x=null,await S.setStatus("opening"),!await p(i))return await S.setStatus("openFailed"),!0;return d(),!0}catch(t){return e(),l.qj().warning("Failed to install app in Applications folder",{safe:{errorType:t instanceof Error?t.name:typeof t}}),await S.setStatus("failed"),!0}finally{x?.()}}()||!await Z.A(eu,e.waitForInteractiveLaunch))return;let n="win32"===process.platform&&o.app.isPackaged&&null!=process.resourcesPath&&!process.env.CODEX_CLI_PATH?.trim()&&"1"===K.C("codexWindowsAppContainedCore",{candidates:[x().join(process.resourcesPath,"app.asar","package.json")]}),i=es.o(ec),s=!1;if(n||i)try{var c,p;let e,t=er.w(),a=t?.getCurrentPackageFamily();o.app.isPackaged&&null==a&&l.qj().warning("windows_runtime_framework_identity_unavailable",{safe:{buildFlavor:ec,appVersion:o.app.getVersion(),architecture:process.arch,failureReason:null==t?"native-addon-unavailable":"no-package-identity",appContainedCoreBuild:n,shouldUseWindowsRuntimeFrameworks:i,hasDoNotDeElevateSwitch:o.app.commandLine.hasSwitch("do-not-de-elevate")}}),a&&n&&(process.env.CODEX_WINDOWS_SANDBOX_PACKAGE_FAMILY=a);let r=Y.A(await Y.V(l.wl()),await en.e()!=null),u=r.core||n&&null!=a&&(c=process.getSystemVersion(),p=t?.getWindowsUpdateBuildRevision()??null,(e=Number(c.split(".")[2]))>26200||(26100===e||26200===e)&&null!=p&&p>=9278);s=null!=a&&u,l.Rb(u),es.t(r.primary)}catch(e){l.Rb(null),es.q(!1),l.qj().warning("windows_runtime_framework_gate_hydration_failed",{safe:{buildFlavor:ec,...ei.l(e)},sensitive:{error:e}})}let m={phase:"bootstrap-import-main"};try{if(await r.initialize(),n&&s&&(l.ln(process.resourcesPath),process.env.CODEX_WINDOWS_REGISTERED_CORE="1"),n||i){let e=n&&s?"app-package":"bundled";l.qj().info("windows_core_runtime_launch_selected",{safe:{buildFlavor:ec,architecture:process.arch,coreGateEnabledAtStartup:s,selectedRuntimeSource:e}})}await es.e({buildFlavor:ec}).catch(e=>{l.qj().warning("windows_primary_runtime_framework_activation_failed",{safe:{buildFlavor:ec,...ei.l(e)},sensitive:{error:e}})});let{loadMain:e}=await a.e(916).then(()=>a(9319)),{runMainAppStartup:t}=await e();await t("startup-task"===eg)}catch(a){for(let e of o.BrowserWindow.getAllWindows())e.isDestroyed()||e.destroy();if(l.qj().error("Desktop bootstrap failed to start the main app",{safe:m,sensitive:{error:a}}),t.captureException(a,{tags:m}),"1"===process.env.CODEX_ELECTRON_START_IN_BACKGROUND)return void o.app.exit(1);await r.startUpdaterAfterStartupFailure(),await e.waitForInteractiveLaunch()&&await async function e(t){let{appUpdates:a}=g.q(),r=a.getIsUpdateReady()?["install-update","quit"]:a.hasUpdater()?["check-for-updates","quit"]:["quit"],n=await o.dialog.showMessageBox({type:"error",buttons:r.map(e=>eo[e]),defaultId:0,cancelId:r.length-1,message:`${o.app.getName()} failed to start.`,detail:t instanceof Error?t.message:"The main desktop app failed during startup.",noLink:!0});switch(r[n.response]??"quit"){case"install-update":await a.installUpdatesIfAvailable();break;case"check-for-updates":await a.checkForUpdates();break;case"quit":o.app.quit();return}"win32"===process.platform&&await e(t)}(a)}})}else l.qj().info("Exiting second desktop instance",{safe:{packaged:o.app.isPackaged,platform:process.platform}}),o.app.exit(0)},45226(e,t,a){a.r(t),a.d(t,{},{startBootstrap:function(){return Promise.resolve().then(()=>a(80780))}})}};
//# sourceMappingURL=early-bootstrap-719-969d29c3bcb5641b.js.map