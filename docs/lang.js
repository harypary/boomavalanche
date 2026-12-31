(function(){var r=document.documentElement,q=new URLSearchParams(location.search).get("lang"),s;try{s=localStorage.getItem("l")}catch(e){}
function set(l){r.dataset.l=r.lang=l;document.title=document.querySelector("title").dataset[l]}
set(q=="ja"||q=="en"?q:s||((navigator.language||"").slice(0,2)=="ja"?"ja":"en"));
addEventListener("DOMContentLoaded",function(){document.querySelector("nav button").onclick=function(){var l=r.dataset.l=="ja"?"en":"ja";set(l);try{localStorage.setItem("l",l)}catch(e){}}})})()