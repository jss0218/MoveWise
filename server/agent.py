import os
from concurrent.futures import ThreadPoolExecutor
from typing import Any, Dict, List

from data_sources.complaints import get_311_complaints
from data_sources.crime import get_crime_data
from data_sources.fema import get_flood_risk
from data_sources.news import get_local_news
from data_sources.property import get_property_signals
from data_sources.reddit import get_reddit_sentiment
from data_sources.schools import get_school_ratings
from data_sources.walkscore import get_walkability_data

try:
    from langchain_anthropic import ChatAnthropic
    from langchain_core.messages import HumanMessage, SystemMessage
except ImportError:
    ChatAnthropic = None
    HumanMessage = None
    SystemMessage = None


class MoveWiseAgent:
    def __init__(self, vectorstore) -> None:
        self.vectorstore = vectorstore
        self.model = None
        api_key = os.getenv("ANTHROPIC_API_KEY", "")

        if ChatAnthropic and api_key:
            try:
                self.model = ChatAnthropic(model="claude-3-5-sonnet-latest", api_key=api_key)
            except Exception:
                self.model = None

    def _strict_real_enabled(self) -> bool:
        # Default to mixed mode so sections can still render with fallback data
        # unless the user explicitly forces strict live-only mode.
        flag = (os.getenv("STRICT_REAL_DATA", "false") or "").strip().lower()
        return flag in {"1", "true", "yes", "on"}

    def _mark_unavailable(self, reason: str = "Live data unavailable for this section.") -> Dict[str, str]:
        return {"error": reason}

    def _is_live_section(self, section_name: str, section_data: Dict[str, Any]) -> bool:
        if section_name == "what_residents_say":
            mode = section_data.get("source_mode", "")
            return mode in {"reddit_api", "reddit_public"}

        if section_name == "recent_news":
            highlights = section_data.get("highlights", [])
            if not highlights:
                return False
            return any(
                isinstance(item, dict)
                and str(item.get("source", "")) not in {"", "Local News"}
                for item in highlights
            )

        source = section_data.get("source")
        return source not in {"fallback", "", None}

    def _strict_verdict(self, report: Dict[str, Any], location: str) -> str:
        available = []

        safety = report.get("safety", {})
        if "error" not in safety:
            available.append(f"safety is {safety.get('risk_level', 'unknown')}")

        mobility = report.get("getting_around", {})
        if "error" not in mobility:
            available.append(f"walkability proxy score is {mobility.get('walk_score', 'unknown')}")

        schools = report.get("schools", {})
        if "error" not in schools:
            avg = round(
                (schools.get("elementary", 0) + schools.get("middle", 0) + schools.get("high", 0)) / 3,
                1,
            )
            available.append(f"school proxy score averages {avg}/10")

        flood = report.get("flood_and_climate_risk", {})
        if "error" not in flood:
            available.append(f"flood zone is {flood.get('zone', 'unknown')}")

        if available:
            return (
                f"For {location}, live data indicates that "
                + ", ".join(available[:3])
                + ". Sections without live data are intentionally marked unavailable."
            )

        return (
            "No live neighborhood data sources were available for this address at request time. "
            "MoveWise is intentionally withholding generated facts until live data is retrieved."
        )

    def _generate_verdict(self, location: str, report: Dict[str, Any]) -> str:
        if self.model and HumanMessage and SystemMessage:
            try:
                prompt = (
                    "You are MoveWise, an honest neighborhood analyst for home buyers. "
                    "Given this data, write a concise 2-3 sentence verdict that is practical and candid."
                )
                user_payload = {
                    "location": location,
                    "safety": report["safety"],
                    "residents": report["what_residents_say"],
                    "flood": report["flood_and_climate_risk"],
                    "transport": report["getting_around"],
                    "schools": report["schools"],
                    "investment": report["property_and_investment"],
                    "complaints": report["infrastructure_and_complaints"],
                }
                result = self.model.invoke(
                    [
                        SystemMessage(content=prompt),
                        HumanMessage(content=str(user_payload)),
                    ]
                )
                text = getattr(result, "content", "")
                if isinstance(text, str) and text.strip():
                    return text.strip()
            except Exception:
                pass

        risk = report["safety"]["risk_level"]
        direction = report["property_and_investment"]["direction"]
        walk = report["getting_around"]["walk_score"]
        school_avg = round(
            (
                report["schools"]["elementary"]
                + report["schools"]["middle"]
                + report["schools"]["high"]
            )
            / 3,
            1,
        )

        return (
            f"{location} appears to be a {risk}-risk area with a walk score of {walk} and "
            f"average school performance around {school_avg}/10. "
            f"Home values are currently {direction}, which may suit buyers balancing lifestyle access "
            "with long-term investment potential."
        )

    def _build_resident_quotes(self, location: str, user_query: str) -> List[Dict[str, str]]:
        docs = self.vectorstore.query(location, user_query, top_k=3)
        quotes = []
        for doc in docs:
            quotes.append(
                {
                    "quote": doc["text"],
                    "source": doc["source"],
                    "url": doc["url"],
                }
            )
        return quotes

    def generate_report(self, location: str) -> Dict[str, Any]:
        with ThreadPoolExecutor(max_workers=8) as executor:
            crime_future = executor.submit(get_crime_data, location)
            reddit_future = executor.submit(get_reddit_sentiment, location)
            walk_future = executor.submit(get_walkability_data, location)
            school_future = executor.submit(get_school_ratings, location)
            flood_future = executor.submit(get_flood_risk, location)
            complaints_future = executor.submit(get_311_complaints, location)
            property_future = executor.submit(get_property_signals, location)
            news_future = executor.submit(get_local_news, location)

            crime = crime_future.result()
            reddit = reddit_future.result()
            walk = walk_future.result()
            schools = school_future.result()
            flood = flood_future.result()
            complaints = complaints_future.result()
            property_data = property_future.result()
            news = news_future.result()

        if reddit.get("source_mode") in {"reddit_api", "reddit_public"}:
            self.vectorstore.upsert_documents(location, reddit.get("posts", []))
        self.vectorstore.upsert_documents(
            location,
            [
                {
                    "text": item["headline"],
                    "source": item.get("source", "Local News"),
                    "url": item.get("url", ""),
                }
                for item in news.get("highlights", [])
            ],
        )

        report = {
            "location": location,
            "safety": crime,
            "what_residents_say": {
                "sentiment_score": reddit["sentiment_score"],
                "summary": reddit["summary"],
                "quotes": self._build_resident_quotes(location, "safety noise commute schools value"),
                "source_mode": reddit.get("source_mode", "fallback"),
            },
            "flood_and_climate_risk": flood,
            "getting_around": walk,
            "schools": schools,
            "property_and_investment": property_data,
            "infrastructure_and_complaints": complaints,
            "recent_news": news,
        }

        if report["what_residents_say"]["source_mode"] in {"reddit_api", "reddit_public"} and not report["what_residents_say"]["quotes"]:
            report["what_residents_say"]["quotes"] = [
                {
                    "quote": post.get("text", ""),
                    "source": post.get("source", "Reddit"),
                    "url": post.get("url", ""),
                }
                for post in reddit.get("posts", [])[:3]
                if post.get("text")
            ]

        if self._strict_real_enabled():
            for key in [
                "safety",
                "what_residents_say",
                "flood_and_climate_risk",
                "getting_around",
                "schools",
                "property_and_investment",
                "infrastructure_and_complaints",
                "recent_news",
            ]:
                section = report.get(key, {})
                if isinstance(section, dict) and not self._is_live_section(key, section):
                    report[key] = self._mark_unavailable()

            report["overall_verdict"] = self._strict_verdict(report, location)
            return report

        report["overall_verdict"] = self._generate_verdict(location, report)
        return report

    def answer_followup(self, message: str, context: Dict[str, Any]) -> Dict[str, Any]:
        report = context.get("report", {}) if isinstance(context, dict) else {}
        location = report.get("location", "the selected neighborhood")

        citations = []
        residents = report.get("what_residents_say", {})
        for quote in residents.get("quotes", [])[:3]:
            citations.append(
                {
                    "source": quote.get("source", "source"),
                    "url": quote.get("url", ""),
                }
            )

        if self.model and HumanMessage and SystemMessage and report:
            try:
                result = self.model.invoke(
                    [
                        SystemMessage(
                            content=(
                                "You are MoveWise follow-up assistant. Answer based strictly on provided report context. "
                                "If uncertain, say what data is missing. Keep it concise and practical for home buyers."
                            )
                        ),
                        HumanMessage(
                            content=f"Question: {message}\nReport context: {report}"
                        ),
                    ]
                )
                answer = getattr(result, "content", "")
                if isinstance(answer, str) and answer.strip():
                    return {"answer": answer.strip(), "citations": citations}
            except Exception:
                pass

        answer = (
            f"Based on the report for {location}, key trade-offs center on safety level "
            f"({report.get('safety', {}).get('risk_level', 'unknown')}), school ratings, and local sentiment. "
            "If you want, I can break this down into a side-by-side checklist for budget, commute, and family priorities."
        )
        return {"answer": answer, "citations": citations}
