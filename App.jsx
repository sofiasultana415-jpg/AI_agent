import { useState, useEffect, useRef } from "react";
import "./App.css";

function App() {
  // 🔐 Create / load session id
  const [sessionId] = useState(() => {
    const existing = localStorage.getItem("session_id");
    if (existing) return existing;
    const newId = crypto.randomUUID();
    localStorage.setItem("session_id", newId);
    return newId;
  });

  const [messages, setMessages] = useState([
    { sender: "bot", text: "Hello 👋 Welcome to MedLife Clinic. How can I help you?" }
  ]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const chatEndRef = useRef(null);

  // Auto-scroll
  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const sendMessage = async () => {
    if (!input.trim()) return;

    const userMessage = input;
    const newMessages = [...messages, { sender: "user", text: userMessage }];
    setMessages(newMessages);
    setInput("");
    setLoading(true);

    try {
      const res = await fetch("https://your-backend.onrender.com/chat", {
 
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({
          message: userMessage,
          session_id: sessionId   // 🧠 MEMORY HERE
        })
      });

      const data = await res.json();

      setMessages([
        ...newMessages,
        { sender: "bot", text: data.reply }
      ]);
    } catch {
      setMessages([
        ...newMessages,
        { sender: "bot", text: "❌ Server not responding" }
      ]);
    }

    setLoading(false);
  };

  return (
    <div className="app">
      <div className="chat-header">🏥 MedLife AI Assistant</div>

      <div className="chat-box">
        {messages.map((msg, i) => (
          <div key={i} className={`chat-row ${msg.sender}`}>
            <div className="avatar">
              {msg.sender === "bot" ? "🤖" : "👤"}
            </div>
            <div className="bubble">{msg.text}</div>
          </div>
        ))}

        {loading && (
          <div className="chat-row bot">
            <div className="avatar">🤖</div>
            <div className="bubble typing">Typing...</div>
          </div>
        )}

        <div ref={chatEndRef} />
      </div>

      <div className="input-area">
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Type a message..."
          onKeyDown={(e) => e.key === "Enter" && sendMessage()}
        />
        <button onClick={sendMessage}>➤</button>
      </div>
    </div>
  );
}

export default App;
