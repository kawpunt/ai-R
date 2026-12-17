"use strict";exports.ids=[113],exports.modules={87496(e,a,t){var l=t(86697),i=t(4482),s=t(37119),o=t(93572);t.d(a,{},{showStartupRecoveryDialog:async function(e){let a;await i.app.whenReady(),await s.d((0,l.join)(i.app.getAppPath(),".."));let t=s.F(),n=[t.formatMessage(o.M.retry)];null==e&&n.push(t.formatMessage(o.M.signOut)),n.push(t.formatMessage(o.M.quit));let r=n.length-1;if(null==e)a=t.formatMessage(o.M.detail);else if(null==e.filePath)a=t.formatMessage({...o.M.configDetailWithoutLocation,values:{detail:e.detail,paragraphBreak:`

`}});else{let l=[e.filePath,e.line,e.column].filter(e=>null!=e).join(":"),i=`${l}: `;a=t.formatMessage({...o.M.configDetailWithLocation,values:{location:l,detail:e.detail.startsWith(i)?e.detail.slice(i.length):e.detail,paragraphBreak:`

`,lineBreak:`
`}})}let{response:g}=await i.dialog.showMessageBox({type:"warning",message:null==e?t.formatMessage(o.M.title):t.formatMessage(o.M.configTitle),detail:a,buttons:n,defaultId:0,cancelId:r,noLink:!0});return g===r?"quit":null==e&&1===g?"sign-out":"retry"}})}};
//# sourceMappingURL=early-bootstrap-113-8c6aa502a97fa38d.js.map