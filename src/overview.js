/* Preserve bookmarks to the former long Overview. */
(function(){
  const previousSections=["statements", "statements-title", "lrc-cruise-climb", "lrc-title", "mach080-084", "mach080-title", "cruise-production-108", "cruise-production-title", "terminal-responses-266", "terminal-responses-title", "check-2241", "check-2241-title", "crossing-and-endings", "ce-title", "displacement-2241-0011", "displacement-title", "earlier-revision-notes", "closure", "mach084"];
  function followPreviousSection(){let id;try{id=decodeURIComponent(location.hash.slice(1));}catch(error){return;}if(previousSections.includes(id)&&!document.getElementById(id))location.replace("experiments.html"+location.hash);}
  if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",followPreviousSection,{once:true});else followPreviousSection();
  window.addEventListener("hashchange",followPreviousSection);
})();
