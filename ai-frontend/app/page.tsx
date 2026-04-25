"use client";

import { useState } from "react";

export default function Home() {
  const [output, setOutput] = useState("");
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);

  const startStream = async () => {
    setOutput("");
    setLoading(true);

    try {
      const res = await fetch("http://100.25.219.26:8000/stream", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "Authorization": "Bearer test-user"
        },
        body: JSON.stringify({
          input: input,
          user_id: "test-user"
        }),
      });

      if (!res.ok) {
        const text = await res.text();
        setOutput(`❌ Error ${res.status}: ${text}`);
        setLoading(false);
        return;
      }

      if (!res.body) {
        setOutput("❌ No response body");
        setLoading(false);
        return;
      }

      const reader = res.body.getReader();
      const decoder = new TextDecoder();

      let result = "";

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        const chunk = decoder.decode(value, { stream: true });

        console.log("CHUNK:", chunk);

        result += chunk;
        setOutput(result);
      }

      if (!result) {
        setOutput("⚠️ Empty response from backend");
      }

    } catch (err: any) {
      console.error(err);
      setOutput(`❌ Request failed: ${err.message}`);
    }

    setLoading(false);
  };

  return (
    <div style={{ padding: 40 }}>
      <h1>AI Chat</h1>

      <input
        value={input}
        onChange={(e) => setInput(e.target.value)}
        placeholder="Ask something..."
        style={{ padding: 8, width: 300 }}
      />

      <button onClick={startStream} style={{ marginLeft: 10 }}>
        {loading ? "Loading..." : "Ask AI"}
      </button>

      <pre style={{ marginTop: 20, whiteSpace: "pre-wrap" }}>
        {output}
      </pre>
    </div>
  );
}