'use strict';
const http=require('node:http');
const path=require('node:path');
const fs=require('node:fs');
const api=require('./api/index');
const root=path.join(__dirname,'public');
const mime={'.html':'text/html; charset=utf-8','.css':'text/css; charset=utf-8','.js':'application/javascript; charset=utf-8','.json':'application/json; charset=utf-8','.jpg':'image/jpeg','.jpeg':'image/jpeg','.png':'image/png','.webp':'image/webp','.svg':'image/svg+xml','.ico':'image/x-icon'};
const port=Number(process.env.PORT||3000);
const home=fs.readFileSync(path.join(root,'index.html'),'utf8');
function publicOrigin(req){
 const protocol=req.headers['x-forwarded-proto']?.split(',')[0]==='https'?'https':'http';
 const url=new URL(process.env.SITE_URL || protocol+'://'+req.headers.host);
 if(!['http:','https:'].includes(url.protocol))throw new Error('SITE_URL inválida');
 return url.origin;
}
http.createServer(async(req,res)=>{
 try{
  const url=new URL(req.url,'http://localhost');
  if(url.pathname==='/health'){res.writeHead(200,{'Content-Type':'application/json'});res.end(JSON.stringify({ok:true}));return}
  if(url.pathname.startsWith('/api/')){
   req.query=Object.fromEntries(url.searchParams);
   if(url.pathname==='/api/catalog')req.query.route='catalog';
   if(url.pathname==='/api/orders')req.query.route='orders';
   req.setEncoding('utf8');
   let input='';for await(const chunk of req){input+=chunk;if(input.length>9_000_000){res.writeHead(413);res.end('Payload demasiado grande');return}}
   if(input){try{req.body=JSON.parse(input)}catch{res.writeHead(400);res.end('JSON inválido');return}}
   return await api(req,res);
  }
  let pathname=url.pathname==='/'?'/index.html':url.pathname==='/admin'?'/admin.html':url.pathname;
  let filename=path.resolve(root,'.'+decodeURIComponent(pathname));
  if(!filename.startsWith(root+path.sep)){res.writeHead(403);res.end('Acceso denegado');return}
  fs.stat(filename,(err,stat)=>{
   if(err||!stat.isFile()){res.writeHead(404);res.end('No encontrado');return}
   res.setHeader('Content-Type',mime[path.extname(filename)]||'application/octet-stream');
   res.setHeader('X-Content-Type-Options','nosniff');
   if(pathname==='/admin.html')res.setHeader('X-Robots-Tag','noindex, nofollow');
   if(pathname.startsWith('/assets/'))res.setHeader('Cache-Control','public, max-age=2592000');
   if(filename===path.join(root,'index.html')){
    try{const origin=publicOrigin(req);res.end(home.replaceAll('{{ORIGIN}}',()=>origin))}
    catch{res.writeHead(400);res.end('URL inválida')}
    return;
   }
   fs.createReadStream(filename).pipe(res);
  });
 }catch(e){console.error('HTTP error',e.message);if(!res.headersSent){res.writeHead(500);res.end('Error del servidor')}}
}).listen(port,'0.0.0.0',()=>console.log('Grata Luz disponible en el puerto '+port));
