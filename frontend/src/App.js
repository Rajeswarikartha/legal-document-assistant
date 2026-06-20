import {useState,useEffect} from "react";
import "./App.css";

function App() {
const[documents,setDocuments]=useState([]);
const[messages,setMessages]=useState([]);
const[isUploading,setIsUploading]=useState(false);
const[input,setInput]=useState("");
const[isLoading,setIsLoading]=useState(false);

const fetchdocuments=async()=>{
  const response=await fetch("http://localhost:8000/documents");
  const data=await response.json();
  setDocuments(data);
}

useEffect(()=>{
  fetchdocuments();
},[]);



const handleUpload=async(event)=>{
  const file=event.target.files[0];
  setIsUploading(true);

  const formData=new FormData();
  formData.append("file",file);

  await fetch("http://localhost:8000/ingest", {
    method:"POST",
    body:formData,
  });
  setIsUploading(false);
  fetchdocuments();
}



const sendmessage=async()=>{
  const userMessage={sender:"user",text:input};
  setMessages((prev)=>[...prev,userMessage]);
  setInput("");
  setIsLoading(true);

  const response=await fetch("http://localhost:8000/query",{
    method:"POST",
    headers:{"Content-Type":"application/json"},
    body:JSON.stringify({question:input}),
  })

  const data=await response.json();
  const agentMessage={sender:"agent",text:data};
  setMessages((prev)=>[...prev,agentMessage]);
  setIsLoading(false);
};

return (
  <div className="app-container">
    <div className="sidebar">
      <h1>Legal Document Assistant</h1>
      <p className="subtitle">RAG-powered legal document Q&A</p>

      <h2>Documents</h2>
      <label className="upload-label">
        {isUploading ? "Uploading..." : "+ Upload PDF"}
        <input type="file" onChange={handleUpload} />
      </label>

      <ul className="document-list">
        {documents.length === 0 && (
          <li className="empty">No documents yet</li>
        )}
        {documents.map((doc, index) => (
          <li key={index}>{doc}</li>
        ))}
      </ul>
    </div>

    <div className="chat-area">
      <div className="chat-header">
        <h2>Chat</h2>
      </div>

      <div className="messages">
        {messages.length === 0 && (
          <p className="empty-state">Ask a question about your documents to get started.</p>
        )}
        {messages.map((msg, index) => (
          <div key={index} className={`message-row ${msg.sender}`}>
            <div className="message-bubble">
              <span className="message-label">{msg.sender}</span>
              {msg.text}
            </div>
          </div>
        ))}
        {isLoading && <p className="thinking">Thinking...</p>}
      </div>

      <div className="input-bar">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask a question about your documents..."
        />
        <button onClick={sendmessage} disabled={isLoading}>Send</button>
      </div>
    </div>
  </div>
);

}



export default App;
