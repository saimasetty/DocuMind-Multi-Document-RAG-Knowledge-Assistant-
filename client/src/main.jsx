import React,{useEffect,useRef,useState} from "react";
import {createRoot} from "react-dom/client";
import "./style.css";

const API="http://127.0.0.1:8000";

function App(){
 const [docs,setDocs]=useState([]),[msgs,setMsgs]=useState([]),[sid,setSid]=useState("");
 const [q,setQ]=useState(""),[uploading,setUploading]=useState(false),[asking,setAsking]=useState(false),[status,setStatus]=useState("");
 const fileRef=useRef();

 async function load(){const r=await fetch(`${API}/documents`);if(!r.ok)throw Error("Could not load documents.");setDocs(await r.json());}
 async function session(){const r=await fetch(`${API}/chat/sessions`,{method:"POST"});const d=await r.json();setSid(d.session_id);}
 useEffect(()=>{load().catch(e=>setStatus(e.message));session().catch(e=>setStatus(e.message));},[]);

 async function upload(){
  const f=fileRef.current.files[0];if(!f)return;
  setUploading(true);setStatus("");
  const body=new FormData();body.append("file",f);
  try{const r=await fetch(`${API}/documents/upload`,{method:"POST",body});const d=await r.json();if(!r.ok)throw Error(d.detail||"Upload failed.");setStatus(`Indexed ${d.file_name} — ${d.total_chunks} chunks.`);fileRef.current.value="";await load();}
  catch(e){setStatus(e.message)}finally{setUploading(false)}
 }
 async function remove(id){
  if(!confirm("Delete this document and all vectors?"))return;
  const r=await fetch(`${API}/documents/${id}`,{method:"DELETE"});if(r.ok){await load();setStatus("Document deleted.");}
 }
 async function ask(e){
  e.preventDefault();const text=q.trim();if(!text||!sid||asking)return;
  setQ("");setMsgs(m=>[...m,{role:"user",message:text}]);setAsking(true);
  try{const r=await fetch(`${API}/chat`,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({session_id:sid,question:text})});
   const d=await r.json();if(!r.ok)throw Error(d.detail||"Chat failed.");setMsgs(m=>[...m,{role:"assistant",message:d.answer,sources:d.sources||[]}]);
  }catch(e){setMsgs(m=>[...m,{role:"assistant",message:e.message,sources:[]}])}finally{setAsking(false)}
 }

 return <div className="app">
  <aside className="sidebar">
   <div className="brand"><div className="logo">D</div><div><b>DocuMind</b><span>RAG Knowledge Assistant</span></div></div>
   <section><label>UPLOAD DOCUMENT</label><input ref={fileRef} type="file" accept=".pdf,.txt,.docx"/><button onClick={upload} disabled={uploading}>{uploading?"Indexing...":"Upload & Index"}</button><small>PDF, TXT, DOCX • max 20 MB</small></section>
   <section><label>INDEXED DOCUMENTS</label>{docs.length===0&&<small>No documents indexed.</small>}{docs.map(d=><div className="doc" key={d.id}><div><b title={d.file_name}>{d.file_name}</b><small>{d.total_chunks} chunks • {d.file_type.toUpperCase()}</small></div><button className="x" onClick={()=>remove(d.id)}>×</button></div>)}</section>
   <div className="status"><i/> {status||"RAG system ready"}</div>
  </aside>
  <main>
   <header><div><label>DOCUMENT INTELLIGENCE</label><h1>Ask your documents.</h1><p>Every question is retrieved from your indexed documents before the LLM answers.</p></div><div className="flow">Retrieval <b>→</b> Context <b>→</b> LLM</div></header>
   <div className="notice"><b>Grounded answers:</b> chat history helps understand follow-ups, but documents remain the source of truth for every question.</div>
   <section className="chat">
    {msgs.length===0?<div className="welcome"><div className="big">⌕</div><h2>Start a document conversation</h2><p>Upload documents, then ask a question.</p><div className="examples"><button onClick={()=>setQ("What is the leave policy?")}>Leave policy</button><button onClick={()=>setQ("What is the travel reimbursement limit?")}>Travel limit</button><button onClick={()=>setQ("What about casual leave?")}>Follow-up example</button></div></div>:
     msgs.map((m,i)=><div className={"msg "+m.role} key={i}><div className="avatar">{m.role==="user"?"YOU":"AI"}</div><div className="bubble"><div className="text">{m.message}</div>{m.sources?.length>0&&<div className="sources"><label>SOURCES</label>{m.sources.map((s,j)=><div className="source" key={j}><b>{s.document_name}</b><span>Page {s.page_number??"N/A"} • Similarity {s.similarity}</span><p>{s.chunk_text}</p></div>)}</div>}</div></div>)}
    {asking&&<div className="typing">Retrieving chunks and generating answer…</div>}
   </section>
   <form className="composer" onSubmit={ask}><input value={q} onChange={e=>setQ(e.target.value)} placeholder="Ask a question about your documents..." disabled={asking}/><button disabled={asking||!q.trim()}>Ask</button></form>
   <footer>Local embeddings • ChromaDB • SQLite • Source-backed responses</footer>
  </main>
 </div>
}
createRoot(document.getElementById("root")).render(<App/>);
