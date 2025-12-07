import os
import json
import requests
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt

# Ollama server URL, from environment or default
OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434")

def chat_page(request):
    """
    Renders a minimal inline HTML GUI for chat with Ollama.
    """
    html = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
      <meta charset="UTF-8">
      <title>Ollama Chat</title>
      <style>
        body { font-family: Arial; margin:0; padding:0; display:flex; justify-content:center; align-items:center; height:100vh; background:#f5f5f7; }
        .chat-container { width:500px; height:600px; background:white; border-radius:10px; box-shadow:0 0 20px rgba(0,0,0,0.15); display:flex; flex-direction:column; overflow:hidden; }
        .header { background:#4b73ff; color:white; font-size:20px; font-weight:bold; text-align:center; padding:15px; }
        .messages { flex:1; padding:15px; overflow-y:auto; }
        .msg { padding:10px 15px; margin:8px 0; border-radius:10px; max-width:90%; line-height:1.4; }
        .user { background:#d9e7ff; align-self:flex-end; }
        .bot { background:#eeeeee; align-self:flex-start; }
        .input-area { display:flex; padding:10px; border-top:1px solid #ddd; }
        #prompt { flex:1; padding:10px; border-radius:5px; border:1px solid #ccc; font-size:16px; }
        button { padding:10px 20px; margin-left:10px; border:none; border-radius:5px; background:#4b73ff; color:white; cursor:pointer; font-size:16px; }
        button:hover { background:#375be0; }
      </style>
    </head>
    <body>
      <div class="chat-container">
        <div class="header">Ollama Chat (phi3:mini)</div>
        <div class="messages" id="messages"></div>
        <div class="input-area">
          <input type="text" id="prompt" placeholder="Ask something..." />
          <button onclick="send()">Send</button>
        </div>
      </div>

      <script>
        async function send() {
          const prompt = document.getElementById('prompt').value;
          if(!prompt.trim()) return;
          addMessage(prompt,'user');
          document.getElementById('prompt').value='';

          try {
            const res = await fetch("/chat/", {
              method:"POST",
              headers:{ "Content-Type":"application/x-www-form-urlencoded" },
              body:"prompt="+encodeURIComponent(prompt)
            });
            const data = await res.json();
            addMessage(data.response || data.error || "No response","bot");
          } catch(err) {
            addMessage("Error: "+err,"bot");
          }
        }

        function addMessage(text,type){
          const container=document.getElementById('messages');
          const div=document.createElement('div');
          div.className='msg '+type;
          div.innerText=text;
          container.appendChild(div);
          container.scrollTop=container.scrollHeight;
        }
      </script>
    </body>
    </html>
    """
    return HttpResponse(html)


@csrf_exempt
def chat_api(request):
    """
    Handles POST requests to /chat/, sends prompt to Ollama phi3:mini, returns JSON response.
    """
    if request.method == "GET":
        return JsonResponse({"message": "Use POST with prompt"})

    if request.method == "POST":
        prompt = request.POST.get("prompt", "")
        if not prompt:
            return JsonResponse({"error": "Prompt missing"}, status=400)

        try:
            response = requests.post(
                f"{OLLAMA_URL}/api/generate",
                json={"model": "phi3:mini", "prompt": prompt},
                timeout=120
            )
            if response.status_code != 200:
                return JsonResponse({"error": "Ollama error", "details": response.text}, status=500)

            data = response.json()
            return JsonResponse({"response": data.get("response", "")})

        except requests.exceptions.RequestException as e:
            return JsonResponse({"error": "Request failed", "details": str(e)}, status=500)

    return JsonResponse({"error": "Invalid method"}, status=405)

