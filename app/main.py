from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from app.agent import SupportAgent

app = FastAPI(title="Aster & Row Reliable RAG Support Agent")
agent = SupportAgent()

class ChatRequest(BaseModel):
    message: str
    history: list[dict] = []

@app.get("/", response_class=HTMLResponse)
def home():
    return """<!doctype html><html><head><meta charset="utf-8">
    <title>Aster & Row Support</title>
    <style>body{font-family:Arial;max-width:850px;margin:40px auto;padding:0 20px}
    textarea{width:100%;height:90px}button{padding:10px 18px;margin-top:8px}
    pre{white-space:pre-wrap;background:#f5f5f5;padding:16px;border-radius:8px}</style></head>
    <body><h1>Aster & Row Support Agent</h1>
    <p>Evidence-first RAG + customer-safe order lookup.</p>
    <textarea id="q" placeholder="Ask a support question"></textarea><br>
    <button onclick="send()">Send</button><pre id="out"></pre>
    <script>
    let history=[];
    async function send(){
      const message=document.getElementById('q').value;
      const r=await fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({message,history})});
      const d=await r.json();
      document.getElementById('out').textContent=
      "ANSWER\\n"+d.answer+"\\n\\nSOURCES\\n"+(d.sources.length?d.sources.map(x=>"- "+x).join("\\n"):"None")+
      "\\n\\nHUMAN ASSISTANCE\\n"+(d.handoff?"Recommended":"Not needed");
      history.push({role:"user",content:message},{role:"assistant",content:d.answer});
      document.getElementById('q').value="";
    }
    </script></body></html>"""

@app.post("/chat")
def chat(request: ChatRequest):
    return agent.respond(request.message, request.history)
