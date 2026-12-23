/* Self-contained Find button for Atlas pages that do not load the shared menu. Adds one fixed button; changes nothing else on the page. */
(function(){'use strict';if(document.querySelector('.ix-find-btn,.af-standalone-btn'))return;
var b=document.createElement('button');b.type='button';b.className='af-standalone-btn';b.textContent='Find\u2026';b.title='Search the Atlas (press /)';b.setAttribute('aria-haspopup','dialog');
b.style.cssText='position:fixed;right:12px;top:10px;z-index:89;font:13px Tahoma,Verdana,Arial,sans-serif;padding:6px 14px;background:#c0c0c0;color:#000;border:2px solid;border-color:#fff #404040 #404040 #fff;box-shadow:1px 1px 0 #000;cursor:pointer;border-radius:0';
var loading=false;function load(src,cb){var s=document.createElement('script');s.src=src;s.onload=cb;s.onerror=function(){loading=false;b.textContent='Finder unavailable'};document.head.appendChild(s)}
function go(){if(window.AtlasFinder){window.AtlasFinder.toggle(b);return}if(loading)return;loading=true;load('data/finder/index.js?v=20261223c',function(){load('finder.js?v=20261223c',function(){loading=false;window.AtlasFinder.toggle(b)})})}
b.addEventListener('click',go);
document.addEventListener('keydown',function(e){var t=e.target,typing=t&&(t.tagName==='INPUT'||t.tagName==='TEXTAREA'||t.tagName==='SELECT'||t.isContentEditable);if((e.key==='/'&&!typing&&!e.ctrlKey&&!e.metaKey)||((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='k')){e.preventDefault();go()}});
function add(){document.body.appendChild(b)}if(document.body)add();else document.addEventListener('DOMContentLoaded',add);
})();
