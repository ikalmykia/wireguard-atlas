"use strict";
(function(root){const C=root.AtlasCIDR;const domains={"ChatGPT / OpenAI":["chatgpt.com","auth.openai.com","api.openai.com","cdn.oaistatic.com","files.oaiusercontent.com","platform.openai.com","sora.com"],"Claude / Anthropic":["claude.ai","api.anthropic.com","console.anthropic.com"],"GitHub / Copilot":["github.com","api.github.com","raw.githubusercontent.com","copilot-proxy.githubusercontent.com","api.githubcopilot.com"],"Gemini / NotebookLM":["gemini.google.com","generativelanguage.googleapis.com","notebooklm.google.com"],"Grok":["grok.com","api.x.ai"],"Perplexity":["www.perplexity.ai","api.perplexity.ai"],"Cursor":["cursor.com","api2.cursor.sh"],"OpenCode":["opencode.ai"],"JetBrains":["www.jetbrains.com","plugins.jetbrains.com","download.jetbrains.com"],"Midjourney":["www.midjourney.com"],"Signal":["signal.org","chat.signal.org"],"Viber":["www.viber.com"],"Snapchat":["www.snapchat.com"],"Apple / FaceTime":["www.apple.com","appleid.apple.com"],"GitLab":["gitlab.com","registry.gitlab.com"],"npm":["registry.npmjs.org","www.npmjs.com"],"PyPI":["pypi.org","files.pythonhosted.org"],"Hugging Face":["huggingface.co"],"Stack Overflow":["stackoverflow.com"],"Notion":["www.notion.so","api.notion.com"],"Slack":["slack.com","app.slack.com"],"Figma":["www.figma.com"],"Canva":["www.canva.com"],"Miro":["miro.com"],"Spotify":["open.spotify.com","api.spotify.com"],"Twitch":["www.twitch.tv"],"TikTok":["www.tiktok.com"],"SoundCloud":["soundcloud.com"],"Vimeo":["vimeo.com"],"Steam":["store.steampowered.com","steamcommunity.com"],"Roblox":["www.roblox.com"],"PlayStation":["www.playstation.com"],"Xbox":["www.xbox.com"],"YouTube":["www.youtube.com","i.ytimg.com"],"WhatsApp":["web.whatsapp.com","www.whatsapp.com"],"Discord":["discord.com","gateway.discord.gg"],"Meta / Instagram / Facebook":["www.instagram.com","www.facebook.com"],"Telegram":["web.telegram.org"],"X / Twitter":["x.com","api.x.com"],"Docker":["hub.docker.com","registry-1.docker.io"],"Reddit":["www.reddit.com"]};
const categories=[
["ai",/chatgpt|openai|claude|anthropic|gemini|notebooklm|grok|perplexity|cursor|midjourney|hugging face|opencode/i],
["messaging",/telegram|whatsapp|discord|signal|viber|snapchat|facetime/i],
["social",/meta|instagram|facebook|twitter|reddit|linkedin|medium/i],
["media",/youtube|netflix|spotify|tiktok|twitch|soundcloud|vimeo|kino|lampa|lostfilm|smarttube|rutracker/i],
["dev",/github|docker|jetbrains|gitlab|npm|pypi|stack overflow|notepad|smartbear|crowdstrike|socradar/i],
["work",/notion|slack|figma|canva|miro|upwork|google play/i],
["games",/steam|roblox|playstation|xbox|fortnite|nintendo/i],
["infra",/cloudflare|cloudfront|google \(вся сеть\)|официальные сети/i]];
function category(name){if(/cloudflare|cloudfront|google \(вся сеть\)|github — официальные/i.test(name))return "infra";return categories.find(([,r])=>r.test(name))?.[0]||"other"}
function build(data,dns={}){const map=new Map();const ensure=name=>{if(!map.has(name))map.set(name,{name,category:category(name),domains:domains[name]||[],entries:[]});return map.get(name)};
 for(const name of Object.keys(domains))ensure(name);
 for(const [id,s] of Object.entries(data.sources||{}))for(const [name,vals] of Object.entries(s.groups||{})){if(!Array.isArray(vals))continue;const nets=C.parse(vals.join(" ")).nets.filter(n=>!(n.start===0n&&n.end===(1n<<BigInt(n.v===4?32:128))-1n));if(nets.length)ensure(name).entries.push({id,date:s.updated_at,nets})}
 for(const [name,vals] of Object.entries(dns)){ensure(name).entries.push({id:"DNS",date:vals.date,nets:vals.nets})}
 return [...map.values()].sort((a,b)=>a.name.localeCompare(b.name));
}
function nets(service){return service?.entries.flatMap(x=>x.nets)||[]}
root.AtlasCatalog={build,nets,categories:[...categories.map(x=>x[0]),"other"],domains};
})(globalThis);