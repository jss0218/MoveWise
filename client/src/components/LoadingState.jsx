function LoadingState() {
  return (
    <div className="mx-auto max-w-3xl animate-rise rounded-3xl border border-white/60 bg-white/70 p-10 shadow-card backdrop-blur">
      <p className="font-display text-2xl">Building your neighborhood intelligence report...</p>
      <p className="mt-3 text-sm text-ink/70">
        MoveWise is checking crime trends, resident sentiment, walkability, schools, and more.
      </p>
      <div className="mt-6 h-2 overflow-hidden rounded-full bg-ink/10">
        <div className="h-full w-2/5 animate-pulse rounded-full bg-rust" />
      </div>
    </div>
  );
}

export default LoadingState;
