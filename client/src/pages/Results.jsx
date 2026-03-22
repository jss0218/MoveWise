import { Link, useLocation, useNavigate } from "react-router-dom";
import ChatBox from "../components/ChatBox";
import ScorePill from "../components/ScorePill";
import SectionCard from "../components/SectionCard";

function sectionUnavailable(section) {
  return Boolean(section && section.error);
}

function safetyTone(riskLevel) {
  if (riskLevel === "low") {
    return "good";
  }
  if (riskLevel === "moderate") {
    return "warn";
  }
  return "bad";
}

function Results() {
  const location = useLocation();
  const navigate = useNavigate();
  const report = location.state?.report;

  if (!report) {
    navigate("/");
    return null;
  }

  return (
    <main className="min-h-screen px-5 py-10">
      <div className="mx-auto max-w-6xl space-y-6">
        <header className="flex flex-col gap-3 rounded-3xl border border-white/70 bg-white/80 p-6 shadow-card backdrop-blur md:flex-row md:items-end md:justify-between">
          <div>
            <p className="text-xs uppercase tracking-[0.2em] text-rust">Neighborhood Intelligence</p>
            <h1 className="mt-2 font-display text-3xl">{report.location}</h1>
          </div>
          <Link
            to="/"
            className="w-fit rounded-full border border-ink/20 px-4 py-2 text-sm font-semibold transition hover:border-rust hover:text-rust"
          >
            New Search
          </Link>
        </header>

        <SectionCard title="Overall Verdict" delay={50}>
          <p className="text-base leading-relaxed">{report.overall_verdict}</p>
        </SectionCard>

        <div className="grid gap-4 md:grid-cols-2">
          <SectionCard title="Safety" delay={80}>
            {sectionUnavailable(report.safety) ? (
              <p className="text-rose-700">{report.safety.error}</p>
            ) : (
              <>
                <div className="mb-3 flex flex-wrap gap-2">
                  <ScorePill label="Risk" value={report.safety.risk_level} type={safetyTone(report.safety.risk_level)} />
                  <ScorePill label="Area" value={`${report.safety.area_per_1000}/1000`} />
                  <ScorePill label="City Avg" value={`${report.safety.city_average_per_1000}/1000`} />
                </div>
                <p>
                  Estimated incident rate is {report.safety.relative_percent}% (city average: {report.safety.city_average_percent}%).
                </p>
                <p className="mt-2 text-xs text-ink/70">
                  Scale: values are incidents per 1,000 residents converted to percent. Example: 32 per 1,000 is about
                  3.2%.
                </p>
              </>
            )}
          </SectionCard>

          <SectionCard title="What Residents Say" delay={120}>
            {sectionUnavailable(report.what_residents_say) ? (
              <p className="text-rose-700">{report.what_residents_say.error}</p>
            ) : (
              <>
                <p className="mb-2">{report.what_residents_say.summary}</p>
                <p className="mb-2 text-xs text-ink/70">
                  This section summarizes online resident discussions. It reflects sentiment and recurring themes, not
                  a full scientific survey.
                </p>
                <div className="space-y-2">
                  {report.what_residents_say.quotes?.map((item, index) => (
                    <blockquote key={`${item.url}-${index}`} className="rounded-xl bg-sand p-3 text-xs">
                      "{item.quote}"
                      <a
                        href={item.url || "#"}
                        target="_blank"
                        rel="noreferrer"
                        className="mt-1 block underline decoration-dotted"
                      >
                        Source
                      </a>
                    </blockquote>
                  ))}
                </div>
              </>
            )}
          </SectionCard>

          <SectionCard title="Flood & Climate Risk" delay={160}>
            {sectionUnavailable(report.flood_and_climate_risk) ? (
              <p className="text-rose-700">{report.flood_and_climate_risk.error}</p>
            ) : (
              <>
                <div className="mb-2 flex flex-wrap gap-2">
                  <ScorePill label="FEMA Zone" value={report.flood_and_climate_risk.zone} />
                  <ScorePill
                    label="Risk"
                    value={report.flood_and_climate_risk.risk_level}
                    type={safetyTone(report.flood_and_climate_risk.risk_level)}
                  />
                </div>
                <p>{report.flood_and_climate_risk.insurance_impact}</p>
                <p className="mt-2 text-xs text-ink/70">
                  FEMA zones indicate flood-hazard categories. In general, higher-risk zones are more likely to carry
                  stricter insurance requirements.
                </p>
              </>
            )}
          </SectionCard>

          <SectionCard title="Getting Around" delay={200}>
            {sectionUnavailable(report.getting_around) ? (
              <p className="text-rose-700">{report.getting_around.error}</p>
            ) : (
              <>
                <div className="flex flex-wrap gap-2">
                  <ScorePill label="Walk" value={report.getting_around.walk_score} type="good" />
                  <ScorePill label="Transit" value={report.getting_around.transit_score} type="neutral" />
                  <ScorePill label="Bike" value={report.getting_around.bike_score} type="good" />
                </div>
                <p className="mt-2">{report.getting_around.description}</p>
                <p className="mt-2 text-xs text-ink/70">Scale: 0-100, where higher means easier day-to-day travel without depending on a car.</p>
              </>
            )}
          </SectionCard>

          <SectionCard title="Schools" delay={240}>
            {sectionUnavailable(report.schools) ? (
              <p className="text-rose-700">{report.schools.error}</p>
            ) : (
              <>
                <div className="flex flex-wrap gap-2">
                  <ScorePill label="Elementary" value={`${report.schools.elementary}/10`} />
                  <ScorePill label="Middle" value={`${report.schools.middle}/10`} />
                  <ScorePill label="High" value={`${report.schools.high}/10`} />
                </div>
                <p className="mt-2 text-xs text-ink/70">
                  Scale: 1-10, where higher generally indicates stronger academic performance indicators relative to
                  nearby options.
                </p>
              </>
            )}
          </SectionCard>

          <SectionCard title="Property & Investment" delay={280}>
            {sectionUnavailable(report.property_and_investment) ? (
              <p className="text-rose-700">{report.property_and_investment.error}</p>
            ) : (
              <>
                <p>
                  Estimated tax rate: {report.property_and_investment.estimated_property_tax_rate_percent}%
                </p>
                <p>
                  12-month value trend: {report.property_and_investment.value_trend_12m_percent}% ({report.property_and_investment.direction})
                </p>
                <p className="mt-2 text-xs text-ink/70">
                  The trend is year-over-year change. Positive means values have risen over the last 12 months;
                  negative means softening prices.
                </p>
              </>
            )}
          </SectionCard>

          <SectionCard title="Infrastructure & Complaints" delay={320}>
            {sectionUnavailable(report.infrastructure_and_complaints) ? (
              <p className="text-rose-700">{report.infrastructure_and_complaints.error}</p>
            ) : (
              <>
                <p className="mb-2">{report.infrastructure_and_complaints.summary}</p>
                <ul className="grid grid-cols-2 gap-2 text-xs">
                  <li>Noise: {report.infrastructure_and_complaints.last_90_days.noise}</li>
                  <li>Pest: {report.infrastructure_and_complaints.last_90_days.pest}</li>
                  <li>Infrastructure: {report.infrastructure_and_complaints.last_90_days.infrastructure}</li>
                  <li>Code violations: {report.infrastructure_and_complaints.last_90_days.code_violations}</li>
                </ul>
                <p className="mt-2 text-xs text-ink/70">
                  Counts are reported incidents in the last 90 days. Higher counts can indicate recurring local issues,
                  but population density also affects totals.
                </p>
              </>
            )}
          </SectionCard>

          <SectionCard title="Recent News" delay={360}>
            {sectionUnavailable(report.recent_news) ? (
              <p className="text-rose-700">{report.recent_news.error}</p>
            ) : (
              <>
                <div className="space-y-2 text-xs">
                  {report.recent_news.highlights.map((item, index) => (
                    <a
                      key={`${item.url}-${index}`}
                      href={item.url || "#"}
                      target="_blank"
                      rel="noreferrer"
                      className="block rounded-xl bg-sand p-3 underline decoration-dotted"
                    >
                      {item.headline}
                    </a>
                  ))}
                </div>
                <p className="mt-2 text-xs text-ink/70">
                  Headlines are recent context signals. Use them to spot major local changes, then open the source for
                  full details.
                </p>
              </>
            )}
          </SectionCard>
        </div>

        <ChatBox report={report} />
      </div>
    </main>
  );
}

export default Results;
