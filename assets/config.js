"use strict";
(function(root){
const C=typeof module!=="undefined"?require("./cidr.js"):root.AtlasCIDR;
function parseList(s){return C.parse(String(s).split(/\r?\n/).map(x=>x.split("#")[0].replace(/^\s*AllowedIPs\s*=\s*/i,"")).join(" "))}
function parseConfig(text){
 const raw=String(text);const lines=raw.match(/[^\r\n]*(?:\r\n|\n|\r|$)/g).filter(Boolean);
 let peers=[],section="",peer=null,hasSections=false;
 for(let i=0;i<lines.length;i++){const body=lines[i].replace(/[\r\n]+$/,""),m=body.match(/^\s*\[([^\]]+)\]\s*(?:#.*)?$/);
 if(m){hasSections=true;section=m[1].trim().toLowerCase();peer=null;if(section==="peer"){peer={header:i,indices:[],values:[],label:""};peers.push(peer)}continue}
 if(section==="peer"&&peer){const a=body.match(/^(\s*AllowedIPs\s*=\s*)([^#]*)(#.*)?$/i);if(a){peer.indices.push(i);peer.values.push(a[2])}const e=body.match(/^\s*Endpoint\s*=\s*([^#]+)/i);if(e)peer.label=e[1].trim()}
 }
 if(!hasSections){if(/^\s*(PrivateKey|PresharedKey|PublicKey|Endpoint|Address|DNS)\s*=/im.test(raw))throw Error("Missing [Peer] section");const p=parseList(raw);return {raw,lines,rawOnly:true,peers:[{header:-1,indices:[],nets:p.nets,invalid:p.invalid,label:"AllowedIPs"}]}}
 if(!peers.length)throw Error("No [Peer] section");
 for(const p of peers){const r=parseList(p.values.join(" "));p.nets=r.nets;p.invalid=r.invalid}
 return {raw,lines,rawOnly:false,peers};
}
function peerNets(conf,index){const ps=index==="all"?conf.peers:[conf.peers[Number(index)]];if(ps.some(x=>!x))throw Error("Select a Peer");if(ps.some(x=>x.invalid.length))throw Error("Invalid AllowedIPs in selected Peer");return ps.flatMap(x=>x.nets)}
function replace(conf,index,nets){
 const list=C.cidrs(nets).join(", ");
 if(conf.rawOnly)return "AllowedIPs = "+list+"\n";
 const p=conf.peers[Number(index)];if(!p)throw Error("Select one target Peer");
 const lines=conf.lines.slice(),eol=conf.raw.includes("\r\n")?"\r\n":conf.raw.includes("\n")?"\n":conf.raw.includes("\r")?"\r":"\n";
 if(p.indices.length){for(let j=0;j<p.indices.length;j++){let i=p.indices[j],line=lines[i],ending=line.match(/[\r\n]+$/)?.[0]||"",body=line.slice(0,line.length-ending.length),m=body.match(/^(\s*AllowedIPs\s*=\s*)([^#]*)(#.*)?$/i);const comment=m[3]||"",space=m[2].match(/\s*$/)[0];lines[i]=j===0?m[1]+list+(comment?(space||" ")+comment:"")+ending:(comment?m[1].match(/^\s*/)[0]+comment+ending:ending)}}
 else{const i=p.header;if(!/[\r\n]$/.test(lines[i]))lines[i]+=eol;lines.splice(i+1,0,"AllowedIPs = "+list+eol)}
 return lines.join("");
}
function calculate(base,incoming,mode){return mode==="replace"?incoming:[...base,...incoming]}
const api={parseList,parseConfig,peerNets,replace,calculate};if(typeof module!=="undefined")module.exports=api;else root.AtlasConfig=api;
})(globalThis);
