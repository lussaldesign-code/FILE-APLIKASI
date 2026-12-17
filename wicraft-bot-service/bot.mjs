import http from 'node:http';
import {randomBytes,timingSafeEqual} from 'node:crypto';
import {readFileSync,writeFileSync,existsSync} from 'node:fs';
import makeWASocket,{useMultiFileAuthState,DisconnectReason} from '@whiskeysockets/baileys';
import QRCode from 'qrcode';
import pino from 'pino';
const tokenFile='admin-token.txt';
if(!existsSync(tokenFile))writeFileSync(tokenFile,randomBytes(32).toString('hex'),{mode:0o600});
const token=readFileSync(tokenFile,'utf8').trim();
let settings={group:'',commands:true,newplayer:false,activity:false};
try{settings=JSON.parse(readFileSync('settings.json','utf8'))}catch{}
let socket,connected=false,qr=null,epoch=0;
const logger=pino({level:'silent'});
async function start(){
 const generation=++epoch;
 const {state,saveCreds}=await useMultiFileAuthState('wa-session');
 socket=makeWASocket({auth:state,logger,markOnlineOnConnect:false});
 socket.ev.on('creds.update',saveCreds);
 socket.ev.on('connection.update',async u=>{
 if(generation!==epoch)return;
 if(u.qr){const image=await QRCode.toDataURL(u.qr);if(generation===epoch&&!connected)qr=image}
 if(u.connection==='open'){connected=true;qr=null;console.log('WhatsApp connected')}
 if(u.connection==='close'){connected=false;qr=null;const code=u.lastDisconnect?.error?.output?.statusCode;if(code!==DisconnectReason.loggedOut)setTimeout(()=>start().catch(console.error),5000);else console.log('Logged out. Stop service and remove wa-session before pairing again.')}
 });
 socket.ev.on('messages.upsert',async ({messages,type})=>{
 if(type!=='notify'||!settings.commands||!connected)return;
 for(const m of messages){if(m.key.fromMe||m.key.remoteJid!==settings.group||!settings.group.endsWith('@g.us'))continue;
 const t=(m.message?.conversation||m.message?.extendedTextMessage?.text||'').trim().toLowerCase();
 const replies={'.menu':'WICRAFT: .menu | .ip | .join | .status','.ip':'wicraft.mcindo.my.id:30821','.join':'https://lussaldesign-code.github.io/FILE-APLIKASI/wicraft/','.status':'Bot online. Status Minecraft belum terintegrasi.'};
 if(replies[t])try{await socket.sendMessage(settings.group,{text:replies[t]})}catch(e){console.error('Reply failed',e.message)}
 }
 });
}
const origin='https://lussaldesign-code.github.io';
const server=http.createServer(async(req,res)=>{
 const send=(status,data)=>{res.writeHead(status,{'Content-Type':'application/json','Cache-Control':'no-store','Access-Control-Allow-Origin':origin,'Access-Control-Allow-Headers':'Authorization, Content-Type','Access-Control-Allow-Methods':'GET, POST, OPTIONS','Access-Control-Allow-Private-Network':'true','Vary':'Origin'});res.end(JSON.stringify(data))};
 if(req.headers.origin&&req.headers.origin!==origin)return send(403,{error:'Origin denied'});
 if(req.method==='OPTIONS')return send(204,{});
 const a=Buffer.from(req.headers.authorization||''),b=Buffer.from('Bearer '+token);
 if(a.length!==b.length||!timingSafeEqual(a,b))return send(401,{error:'Unauthorized'});
 try{
 if(req.method==='GET'&&req.url==='/api/status')return send(200,{connected,qr});
 if(req.method==='GET'&&req.url==='/api/groups'){if(!connected)return send(409,{error:'Not connected'});const groups=Object.values(await socket.groupFetchAllParticipating()).map(g=>({id:g.id,name:g.subject}));return send(200,{groups,selected:settings.group})}
 if(req.method==='POST'&&req.url==='/api/settings'){let raw='';for await(const chunk of req){raw+=chunk;if(raw.length>8192)return send(413,{error:'Too large'})}const d=JSON.parse(raw);if(!connected)return send(409,{error:'Not connected'});const groups=await socket.groupFetchAllParticipating();if(!Object.hasOwn(groups,d.group))return send(400,{error:'Unknown group'});settings={group:d.group,commands:d.commands===true,newplayer:false,activity:false};writeFileSync('settings.json',JSON.stringify(settings));return send(200,{ok:true,notificationsAvailable:false})}
 return send(404,{error:'Not found'});
 }catch(e){console.error(e.message);return send(500,{error:'Service error'})}
});
server.listen(8787,'127.0.0.1',()=>console.log('Admin API: http://127.0.0.1:8787\nToken: '+token));
start().catch(e=>console.error('WhatsApp startup failed:',e.message));