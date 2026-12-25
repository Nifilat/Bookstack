import { Author, Book, BookPage } from "../types";

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api';

async function get<T>(path: string): Promise<T> {
  const response = await fetch(`${API_URL}/books/${path}`);
  if (!response.ok) {
    throw new Error(`Request for ${path} failed with ${response.status}`);
  }
  return response.json();
}

// Matches the slugs the API makes, e.g. "Graphic Novels" -> "graphic-novels"
export function genreSlug(genre: string): string {
  return genre.toLowerCase().replace(/\s+/g, '-');
}

export function fetchBookById(id: string): Promise<Book> {
  return get(`${encodeURIComponent(id)}/`);
}

export function fetchGenres(): Promise<string[]> {
  return get('genres/');
}

export function fetchBooksByGenre(genre: string, page = 1): Promise<BookPage> {
  return get(`?genre=${encodeURIComponent(genre)}&page=${page}`);
}

export function fetchBooksByAuthor(slug: string): Promise<BookPage> {
  return get(`?author=${encodeURIComponent(slug)}`);
}

export function fetchAuthors(): Promise<Author[]> {
  return get('authors/');
}

export function fetchRecommendations(): Promise<Book[]> {
  return get('recommendations/');
}

export function searchBooks(query: string): Promise<Book[]> {
  return get(`search/?q=${encodeURIComponent(query)}`);
}
