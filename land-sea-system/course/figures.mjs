// Optional report build dependencies: npm install --prefix .course-local/report @viz-js/viz @resvg/resvg-js
import fs from "node:fs";
import path from "node:path";
import {createRequire} from "node:module";
const local = path.resolve(".course-local/report/node_modules");
const loadPackage = createRequire(import.meta.url);
const {instance} = loadPackage(path.join(local, "@viz-js/viz"));
const {Resvg} = loadPackage(path.join(local, "@resvg/resvg-js"));
const folder = ".course-local/figures";
const quote = JSON.stringify;
async function main(){
  const viz = await instance();
  fs.mkdirSync(folder,{recursive:true});
  function fig(name,body){
    const graph = 'digraph G {graph [bgcolor="white", pad=.12,nodesep=.22,ranksep=.30]; node [fontname="Arial",fontsize=13,shape=box,style="rounded,filled",fillcolor="#eff6f5",color="#527873",margin=".13,.08"]; edge [fontname="Arial",fontsize=11,color="#3d605c",arrowsize=.75];'+body+'}';
    const svg=viz.renderString(graph,{format:"svg"});
    fs.writeFileSync(folder+"/"+name+".png",new Resvg(svg,{fitTo:{mode:"width",value:1650}}).render().asPng());
  }
  fig("usecases", 'rankdir=LR; op[label="Operations manager",shape=plaintext];f[label="Finance manager",shape=plaintext];v[label="Read-only user",shape=plaintext];subgraph cluster_sys {label="FleetOps";color="#527873";node[shape=ellipse];master[label="Register client and asset"];job[label="Assign asset to job"];service[label="Record maintenance"];bill[label="Issue invoice and export PDF"];view[label="Inspect operational register"]} edge[dir=none];op->{master job service view}; f->bill;v->view;');
  for(const [name,first,validation,commit,show,fail] of [
    ["dispatch","Manager: pick client, asset and start","System: valid references and dates?","Store job and asset links together","Manager: see job in register","Return validation error"],
    ["service","Manager: select asset and enter service","System: valid asset and service input?","Store maintenance with asset ID","Manager: see service and asset code","Correct service details"],
    ["billing","Finance: select client, job, amounts","System: same client and valid amounts?","Save invoice, links and decimal total","Finance: export saved invoice as PDF","Reject without creating invoice"]
  ]){
    fig(name,'s[shape=circle,label="",width=.19,style=filled,fillcolor="#163e39"];end[shape=doublecircle,label="",width=.17,style=filled,fillcolor="#163e39"];a[label='+quote(first)+']; d[label='+quote(validation)+',shape=diamond]; b[label='+quote(commit)+']; c[label='+quote(show)+']; err[label='+quote(fail)+',fillcolor="#f9eddf"];s->a->d;d->b[label="[yes]"];b->c->end;d->err[label="[no]"];err->a[label="revise"];');
  }
  fig("er",'rankdir=LR;Category->Asset[label="classifies"]; Asset->MaintenanceRecord[label="receives"];Client->Assignment[label="commissions"];Asset->AssignmentAsset;Assignment->AssignmentAsset;Assignment->Revenue;Client->Invoice;Invoice->InvoiceAssignment;Assignment->InvoiceAssignment;User->AuditLog[label="may author"];SalaryRecord;');
  fig("arch",'rankdir=TB; b[label="Chrome browser | role-specific pages and forms"]; p[label="Next.js Server Components | session + register queries"]; a[label="Next.js route handlers | validation, roles, PDF"]; orm[label="Prisma Client + MariaDB driver adapter"]; db[label="MySQL 8 | tables, keys and decimal amounts",shape=cylinder];b->p[label=" navigate"];b->a[label=" submit / download"];p->orm;a->orm;orm->db;');
  fig("classes",'rankdir=LR;node[shape=record];UI[label="{InvoicesClient|handleSubmit(event) : Promise}"];API[label="{Invoice route|POST(request) : Response|validateInvoiceInput(body) : data or error}"];roles[label="{Role predicates|canAccessFinancials(role) : boolean}"];orm[label="{PrismaClient|invoice.create(data) : Invoice}"];UI->API[label="JSON"];API->roles;API->orm;');
  const schema=fs.readFileSync("prisma/schema.prisma","utf8");
  const models=Object.fromEntries([...schema.matchAll(/model (\w+) \{([\s\S]*?)\n\}/g)].map(m=>[m[1],m[2]]));
  const enumNames=new Set([...schema.matchAll(/enum (\w+)/g)].map(m=>m[1]));
  const keys={Asset:{categoryId:"Category"},Assignment:{clientId:"Client"},AssignmentAsset:{assignmentId:"Assignment",assetId:"Asset"},MaintenanceRecord:{assetId:"Asset"},Revenue:{assignmentId:"Assignment"},Invoice:{clientId:"Client"},InvoiceAssignment:{invoiceId:"Invoice",assignmentId:"Assignment"},AuditLog:{userId:"User"}};
  for(const [part,names] of Object.entries({operations:["Category","Asset","MaintenanceRecord","AssignmentAsset","Assignment","Client"],finance:["Client","Invoice","InvoiceAssignment","Assignment","Revenue"],access:["User","AuditLog","SalaryRecord"]})){
    let b='rankdir=LR;node[shape=record,style=filled];';
    for(const n of names){
      const fields=[];
      for(const line of models[n].trim().split(/\r?\n/)){
        const [f,t]=line.trim().split(/\s+/);if(!t || f.startsWith("@"))continue;
        const base=t.replace(/[?\[\]]/g,"");if(models[base])continue;
        const type=({String:"varchar",DateTime:"datetime",Decimal:"decimal",Json:"json",Boolean:"bool"})[base]||(enumNames.has(base)?"enum":base);
        fields.push((f==="id"?"PK ":keys[n]?.[f]?"FK ":"")+f+" : "+type+(t.endsWith("?")?"?":"")+(line.includes("@unique")?" UQ":""));
      }
      b+=n+'[label="{'+n+'|'+fields.join('\\l')+'\\l}"];';
    }
    for(const [n,refs] of Object.entries(keys))if(names.includes(n))for(const [f,d] of Object.entries(refs))if(names.includes(d))b+=n+'->'+d+'[label="'+f+'"];';
    fig("physical-"+part,b);
  }
}
main().catch(e=>{console.error(e);process.exitCode=1;});
