import csv
import logging
import re
from collections import Counter
from dataclasses import dataclass
from datetime import datetime

# ---------- Logging (file handling) ----------
logging.basicConfig(
    filename="app.log",
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)


# ---------- Custom exceptions (exception handling) ----------
class FeedbackError(Exception):
    """Base class for project errors."""


class InvalidFileError(FeedbackError):
    """Raised when the input file is missing or has the wrong format."""


class InvalidReviewError(FeedbackError):
    """Raised when a single review row is invalid."""


# ---------- Helper functions ----------
EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
PHONE_RE = re.compile(r"\+?\d[\d\s-]{8,}\d")


def clean_text(text: str) -> str:
    """Lowercase-safe cleanup: strip, collapse whitespace."""
    return re.sub(r"\s+", " ", text).strip()


def mask_pii(text: str) -> str:
    """Ethics: hide emails and phone numbers before sending text to an LLM."""
    text = EMAIL_RE.sub("[EMAIL]", text)
    return PHONE_RE.sub("[PHONE]", text)


# ---------- OOP classes ----------
@dataclass
class Review:
    customer_id: int
    product_id: int
    review_text: str
    rating: int
    review_date: str

    def __post_init__(self):
        if not self.review_text:
            raise InvalidReviewError("Empty review text")
        if not 1 <= self.rating <= 5:
            raise InvalidReviewError(f"Rating out of range: {self.rating}")
        datetime.strptime(self.review_date, "%Y-%m-%d")  # raises ValueError if bad


class ReviewLoader:
    REQUIRED = {"customer_id", "product_id", "review_text", "rating", "review_date"}

    def __init__(self, path: str):
        self.path = path

    def load(self) -> list[Review]:
        reviews, skipped = [], 0
        try:
            with open(self.path, newline="", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                if not reader.fieldnames or not self.REQUIRED <= set(reader.fieldnames):
                    raise InvalidFileError(f"CSV must contain columns: {self.REQUIRED}")
                for line_no, row in enumerate(reader, start=2):
                    try:
                        reviews.append(Review(
                            customer_id=int(row["customer_id"]),
                            product_id=int(row["product_id"]),
                            review_text=mask_pii(clean_text(row["review_text"])),
                            rating=int(row["rating"]),
                            review_date=row["review_date"].strip(),
                        ))
                    except (ValueError, InvalidReviewError) as e:
                        skipped += 1
                        logging.warning("Line %d skipped: %s", line_no, e)
        except FileNotFoundError:
            raise InvalidFileError(f"File not found: {self.path}")
        logging.info("Loaded %d reviews, skipped %d", len(reviews), skipped)
        return reviews


class FeedbackAnalyzer:
    """Placeholder analysis; Step 4 replaces rating logic with an LLM call."""

    def __init__(self, reviews: list[Review]):
        self.reviews = reviews

    @staticmethod
    def rating_to_sentiment(rating: int) -> str:
        return "positive" if rating >= 4 else "neutral" if rating == 3 else "negative"

    def sentiment_counts(self) -> dict:
        return dict(Counter(self.rating_to_sentiment(r.rating) for r in self.reviews))

    def average_rating_by_product(self) -> dict:
        totals: dict[int, list[int]] = {}
        for r in self.reviews:
            totals.setdefault(r.product_id, []).append(r.rating)
        return {pid: round(sum(v) / len(v), 2) for pid, v in totals.items()}


class ReportGenerator:
    def __init__(self, analyzer: FeedbackAnalyzer):
        self.analyzer = analyzer

    def write_report(self, path: str = "report.txt") -> None:
        with open(path, "w", encoding="utf-8") as f:
            f.write("Customer Feedback Report\n" + "=" * 25 + "\n")
            f.write(f"Sentiment counts: {self.analyzer.sentiment_counts()}\n")
            f.write("Average rating by product:\n")
            for pid, avg in self.analyzer.average_rating_by_product().items():
                f.write(f"  Product {pid}: {avg}\n")
        logging.info("Report written to %s", path)


if __name__ == "__main__":
    try:
        data = ReviewLoader("reviews.csv").load()
        ReportGenerator(FeedbackAnalyzer(data)).write_report()
        print(f"Done. Processed {len(data)} reviews. See report.txt and app.log")
    except FeedbackError as e:
        logging.error(e)
        print(f"Error: {e}")