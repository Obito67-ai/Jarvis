from flask import Flask, request, jsonify, render_template_string
import urllib.request, json, urllib.error

app = Flask(__name__)

# ⚠️ PUT YOUR VALID API KEY HERE
API_KEY = "YOUR_KEY_HERE" 
MODEL = "gemini-3.5-flash"  # Changed to the newer model

HTML_CODE = """
<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>J.A.R.V.I.S Brain Test</title>
<style>
 body{background:#000;color:#0ff;font-family:monospace;padding:20px}
 h1{text-align:center;letter-spacing:4px}
 #status{color:#f00;text-align:center;margin-bottom:15px;font-weight:bold}
 textarea{width:100%;background:#001a1a;color:#0ff;border:1px solid #0ff;padding:10px;box-sizing:border-box}
 button{width:100%;padding:14px;background:#0ff;color:#000;font-weight:bold;border:none;margin-top:10px;font-size:16px}
 #reply{border:1px solid #0ff;padding:12px;margin-top:15px;min-height:100px;white-space:pre-wrap;color:#fff; word-wrap:break-word;}
</style>
</head>
<body>
<h1>J.A.R.V.I.S</h1>
<div id="status">BRAIN: NOT CONNECTED</div>
<textarea id="prompt" rows="4">Hello J.A.R.V.I.S</textarea>
<button onclick="ask()">SEND REQUEST</button>
<div id="reply">Waiting for response...</div>

<script>
async function ask(){
 document.getElementById("reply").innerText = "PROCESSING...";
 document.getElementById("status").innerText = "CONNECTING...";
 document.getElementById("status").style.color = "#f00";
 
 try{
   const res = await fetch("/api", {
     method: "POST",
     headers: {"Content-Type":"application/json"},
     body: JSON.stringify({
       text: document.getElementById("prompt").value 
     })
   });
   
   const data = await res.json();
   
   document.getElementById("reply").innerText = data.reply;
   document.getElementById("status").innerText = "✓ BRAIN ONLINE";
   document.getElementById("status").style.color = "#0f0";
   
 }catch(e){ 
   document.getElementById("reply").innerText = "NETWORK ERROR: " + e.message;
   document.getElementById("status").innerText = "CONNECTION FAILED";
 }
}
</script>
</body>
</html>
"""

@app.route('/')
def home():
    return render_template_string(HTML_CODE)

@app.route('/api', methods=['POST', 'OPTIONS'])
def ask():
    if request.method == 'OPTIONS':
        return '', 200
        
    data = request.json
    text = data.get("text", "")
    
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent?key={API_KEY}"
    
    req = urllib.request.Request(
        url,
        data=json.dumps({"contents": [{"parts": [{"text": text}]}]}).encode('utf-8'),
        headers={"Content-Type": "application/json"},
        method="POST"
    )
    
    try:
        with urllib.request.urlopen(req) as r:
            res_data = json.loads(r.read().decode('utf-8'))
        reply = res_data["candidates"][0]["content"]["parts"][0]["text"]
    except urllib.error.HTTPError as e:
        error_body = e.read().decode('utf-8')
        reply = f"GOOGLE ERROR: {error_body}"
    except Exception as e:
        reply = f"PYTHON ERROR: {str(e)}"

    return jsonify({"reply": reply})

if __name__ == '__main__':
    app.run(host="0.0.0.0", port=8080)