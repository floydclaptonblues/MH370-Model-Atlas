// Runs the fits off the main thread. The first message carries the constants, later ones an error setting.
importScripts('bfo_error_model.js?v=20261229','bfo_error_fitter.js?v=20261229');
let F=null;onmessage=e=>{if(!F){F=makeFitter(e.data);return}const[id,s,fine]=e.data;postMessage([id,F(s,fine)])};
