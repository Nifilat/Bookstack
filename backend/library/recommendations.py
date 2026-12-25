"""Suggests books that share genres and authors with the ones a reader saved and liked."""

from collections import Counter
from math import log, sqrt

from books.models import Book

from .models import SavedBook

RATING_WEIGHTS = {5: 2, 4: 1, 3: 0.25, 2: -1, 1: -2}
STATUS_WEIGHTS = {
    SavedBook.Status.READING: 1,
    SavedBook.Status.FINISHED: 0.75,
    SavedBook.Status.WANT_TO_READ: 0.75,
}

# Says how old a book is more than what it is like
BROAD_GENRES = {'classics': 0.2}

SAME_AUTHOR = 0.75
POPULARITY = 0.1
MAX_PER_AUTHOR = 2
# Each time a saved book is the reason for a suggestion, it counts a little less for the next one
REPEATED_REASON = 0.85
# Saved books this close to the best reason are just as fair to name
NEAR_BEST = 0.75


def recommend(user, limit=12):
    """The best unread books, each paired with the saved book that led to it."""
    saved = list(user.saved_books.all())
    if not saved:
        return []

    books = {book.id: book for book in Book.objects.prefetch_related('genres', 'credits__author')}
    genre_counts = Counter(genre for book in books.values() for genre in book.genres.all())
    # Sharing a rare genre says more about taste than sharing a common one
    rarity = {
        genre.id: log(1 + len(books) / count) * BROAD_GENRES.get(genre.slug, 1)
        for genre, count in genre_counts.items()
    }
    genres = {book.id: {genre.id for genre in book.genres.all()} for book in books.values()}
    authors = {book.id: {credit.author_id for credit in book.credits.all()} for book in books.values()}
    most_readers = max(book.readers for book in books.values())

    def likeness(one, other):
        shared = sum(rarity[genre] for genre in genres[one] & genres[other])
        if shared:
            shared /= sqrt(sum(map(rarity.get, genres[one])) * sum(map(rarity.get, genres[other])))
        return shared + (SAME_AUTHOR if authors[one] & authors[other] else 0)

    weights = {entry.book_id: weigh(entry) for entry in saved}
    total = sum(map(abs, weights.values()))
    candidates = {}
    for book_id in books.keys() - weights.keys():
        links = {saved_id: weight * likeness(book_id, saved_id) for saved_id, weight in weights.items()}
        reason = max(links, key=links.get)
        score = sum(links.values()) / total
        if links[reason] > 0 and score > 0:
            popularity = log(1 + books[book_id].readers) / log(2 + most_readers)
            near_best = [saved_id for saved_id in links if links[saved_id] >= NEAR_BEST * links[reason]]
            candidates[book_id] = (score + POPULARITY * popularity, near_best)

    chosen, reasons_used, authors_used = [], Counter(), Counter()
    while candidates and len(chosen) < limit:
        def worth(book_id):
            score, near_best = candidates[book_id]
            return score * REPEATED_REASON ** min(reasons_used[saved_id] for saved_id in near_best), -book_id

        best = max(candidates, key=worth)
        _, near_best = candidates.pop(best)
        if any(authors_used[author] >= MAX_PER_AUTHOR for author in authors[best]):
            continue
        reason = min(near_best, key=lambda saved_id: reasons_used[saved_id])
        chosen.append((books[best], books[reason]))
        reasons_used[reason] += 1
        authors_used.update(authors[best])
    return chosen


def weigh(entry):
    return RATING_WEIGHTS[entry.rating] if entry.rating else STATUS_WEIGHTS[entry.status]
