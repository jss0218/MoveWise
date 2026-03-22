function ScorePill({ label, value, type = "neutral" }) {
  const tone = {
    good: "bg-sage/20 text-sage",
    warn: "bg-amber-200 text-amber-800",
    bad: "bg-rose-200 text-rose-800",
    neutral: "bg-steel/20 text-steel",
  };

  return (
    <div className={`inline-flex items-center gap-2 rounded-full px-3 py-1 text-xs font-semibold ${tone[type]}`}>
      <span>{label}</span>
      <span>{value}</span>
    </div>
  );
}

export default ScorePill;
