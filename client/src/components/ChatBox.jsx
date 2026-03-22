import { useState } from "react";
import { askFollowup } from "../lib/api";

function ChatBox({ report }) {
  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(false);
  const [answer, setAnswer] = useState("");
  const [citations, setCitations] = useState([]);

  async function handleAsk(event) {
    event.preventDefault();
    if (!message.trim()) {
      return;
    }

    try {
      setLoading(true);
      const response = await askFollowup(message.trim(), { report });
      setAnswer(response.answer || "No answer available.");
      setCitations(response.citations || []);
    } catch (error) {
      setAnswer("Unable to fetch follow-up response right now.");
      setCitations([]);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="rounded-2xl border border-white/70 bg-white/80 p-5 shadow-card">
      <h3 className="font-display text-xl">Ask A Follow-up</h3>
      <form className="mt-3 flex flex-col gap-3" onSubmit={handleAsk}>
        <textarea
          className="min-h-24 rounded-xl border border-ink/20 bg-white p-3 text-sm outline-none transition focus:border-rust"
          placeholder="How does this compare to the neighborhood one mile east?"
          value={message}
          onChange={(event) => setMessage(event.target.value)}
        />
        <button
          type="submit"
          className="w-fit rounded-full bg-ink px-5 py-2 text-sm font-semibold text-white transition hover:bg-rust disabled:cursor-not-allowed disabled:opacity-60"
          disabled={loading}
        >
          {loading ? "Thinking..." : "Ask MoveWise"}
        </button>
      </form>

      {answer && (
        <div className="mt-4 rounded-xl bg-sand p-4 text-sm">
          <p>{answer}</p>
          {citations.length > 0 && (
            <div className="mt-3 space-y-1 text-xs text-ink/70">
              <p className="font-semibold">Sources</p>
              {citations.map((item, index) => (
                <a
                  key={`${item.url}-${index}`}
                  href={item.url || "#"}
                  target="_blank"
                  rel="noreferrer"
                  className="block underline decoration-dotted underline-offset-2"
                >
                  {item.source}
                </a>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
}

export default ChatBox;
