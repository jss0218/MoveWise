import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { getAddressSuggestions, searchAddress } from "../lib/api";
import LoadingState from "../components/LoadingState";

function Home() {
  const [address, setAddress] = useState("");
  const [selectedSuggestion, setSelectedSuggestion] = useState(null);
  const [suggestions, setSuggestions] = useState([]);
  const [suggestionsLoading, setSuggestionsLoading] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const navigate = useNavigate();

  useEffect(() => {
    const query = address.trim();
    if (query.length < 3 || selectedSuggestion?.label === query) {
      setSuggestions([]);
      return;
    }

    const timeoutId = setTimeout(async () => {
      try {
        setSuggestionsLoading(true);
        const rows = await getAddressSuggestions(query);
        setSuggestions(rows);
      } catch (requestError) {
        setSuggestions([]);
      } finally {
        setSuggestionsLoading(false);
      }
    }, 250);

    return () => clearTimeout(timeoutId);
  }, [address, selectedSuggestion]);

  function handleAddressChange(value) {
    setAddress(value);
    if (selectedSuggestion?.label !== value) {
      setSelectedSuggestion(null);
    }
  }

  function handleSelectSuggestion(item) {
    setAddress(item.label);
    setSelectedSuggestion(item);
    setSuggestions([]);
    setError("");
  }

  async function handleSearch(event) {
    event.preventDefault();
    if (!address.trim() || !selectedSuggestion) {
      setError("Pick a valid address from the suggestions to continue.");
      return;
    }

    try {
      setError("");
      setLoading(true);
      const data = await searchAddress(selectedSuggestion.label);
      navigate("/results", {
        state: {
          report: data.report,
          query: selectedSuggestion.label,
        },
      });
    } catch (requestError) {
      const message = requestError?.response?.data?.error;
      setError(message || "MoveWise could not fetch a report right now. Try again.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="relative flex min-h-screen items-center px-5 py-16">
      <div className="absolute inset-0 -z-10 bg-[radial-gradient(circle_at_80%_20%,rgba(35,46,90,0.22),transparent_35%),radial-gradient(circle_at_10%_70%,rgba(61,90,115,0.2),transparent_45%)]" />

      <div className="mx-auto w-full max-w-4xl">
        <div className="animate-rise text-center">
          <p className="font-display text-sm uppercase tracking-[0.2em] text-rust">MoveWise</p>
          <h1 className="mt-3 font-display text-4xl leading-tight md:text-6xl">
            Know the block before you buy the house.
          </h1>
          <p className="mx-auto mt-5 max-w-2xl text-sm text-ink/75 md:text-base">
            Type any US address or neighborhood and get an AI-powered, brutally honest neighborhood
            intelligence report in seconds.
          </p>
        </div>

        {loading ? (
          <div className="mt-10">
            <LoadingState />
          </div>
        ) : (
          <form
            onSubmit={handleSearch}
            className="mx-auto mt-10 w-full max-w-3xl rounded-3xl border border-white/70 bg-white/80 p-4 shadow-card backdrop-blur"
          >
            <div className="flex flex-col gap-3 md:flex-row">
              <div className="relative flex-1">
                <input
                  className="w-full rounded-2xl border border-ink/15 bg-white px-4 py-3 text-sm outline-none transition focus:border-rust"
                  placeholder="Start typing a US address"
                  value={address}
                  onChange={(event) => handleAddressChange(event.target.value)}
                />

                {(suggestionsLoading || suggestions.length > 0) && (
                  <div className="absolute left-0 right-0 z-20 mt-2 max-h-72 overflow-auto rounded-2xl border border-ink/10 bg-white p-2 shadow-card">
                    {suggestionsLoading ? (
                      <p className="px-2 py-2 text-xs text-ink/60">Searching addresses...</p>
                    ) : (
                      suggestions.map((item, index) => (
                        <button
                          key={`${item.label}-${index}`}
                          type="button"
                          className="w-full rounded-xl px-3 py-2 text-left text-xs transition hover:bg-sand"
                          onClick={() => handleSelectSuggestion(item)}
                        >
                          {item.label}
                        </button>
                      ))
                    )}
                  </div>
                )}
              </div>

              <button
                type="submit"
                className="rounded-2xl bg-ink px-6 py-3 text-sm font-semibold text-white transition hover:bg-rust disabled:cursor-not-allowed disabled:opacity-60"
                disabled={!selectedSuggestion}
              >
                Generate Report
              </button>
            </div>

            {!selectedSuggestion && address.trim().length >= 3 && (
              <p className="mt-2 text-xs text-ink/60">Select one of the suggested addresses to continue.</p>
            )}
          </form>
        )}

        {error && <p className="mt-4 text-center text-sm text-rose-700">{error}</p>}
      </div>
    </main>
  );
}

export default Home;
