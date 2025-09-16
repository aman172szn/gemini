import React, { useState } from "react";
import axios from "axios";

function App() {
  const [youtubeUrl, setYoutubeUrl] = useState("");
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");
  const [sources, setSources] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setAnswer("");
    setSources([]);
    setError("");
    try {
      const res = await axios.post("http://127.0.0.1:8000/ask", {
        youtube_url: youtubeUrl,
        question: question,
      });
      setAnswer(res.data.answer);
      setSources(res.data.sources);
    } catch (err) {
      setError(err.response?.data?.error || "Something went wrong");
    }
    setLoading(false);
  };

  return (
    <div
      style={{ maxWidth: 600, margin: "40px auto", fontFamily: "sans-serif" }}
    >
      <h2>Video Q&A</h2>
      <form onSubmit={handleSubmit} style={{ marginBottom: 24 }}>
        <div style={{ marginBottom: 12 }}>
          <label>YouTube Video Link:</label>
          <input
            type="text"
            value={youtubeUrl}
            onChange={(e) => setYoutubeUrl(e.target.value)}
            style={{ width: "100%", padding: 8, marginTop: 4 }}
            required
          />
        </div>
        <div style={{ marginBottom: 12 }}>
          <label>Question:</label>
          <input
            type="text"
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            style={{ width: "100%", padding: 8, marginTop: 4 }}
            required
          />
        </div>
        <button
          type="submit"
          disabled={loading}
          style={{ padding: "8px 16px" }}
        >
          {loading ? "Processing..." : "Ask"}
        </button>
      </form>
      {error && <div style={{ color: "red", marginBottom: 12 }}>{error}</div>}
      {answer && (
        <div style={{ marginBottom: 12 }}>
          <strong>Answer:</strong>
          <div>{answer}</div>
        </div>
      )}
      {sources.length > 0 && (
        <div>
          <strong>Source Documents:</strong>
          <ul>
            {sources.map((src, idx) => (
              <li key={idx} style={{ marginBottom: 8 }}>
                {src}
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}

export default App;
