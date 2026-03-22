function SectionCard({ title, children, delay = 0 }) {
  return (
    <section
      className="animate-rise rounded-2xl border border-white/70 bg-white/75 p-6 shadow-card backdrop-blur"
      style={{ animationDelay: `${delay}ms` }}
    >
      <h3 className="font-display text-xl text-ink">{title}</h3>
      <div className="mt-3 text-sm text-ink/85">{children}</div>
    </section>
  );
}

export default SectionCard;
