import { ListedBook, ReadingStatus, Recommendation, SavedBook } from '../types';
import { request } from './request';

export const STATUSES: { value: ReadingStatus; label: string }[] = [
  { value: 'want_to_read', label: 'Want to read' },
  { value: 'reading', label: 'Reading' },
  { value: 'finished', label: 'Finished' },
];

export async function fetchMyBooks(): Promise<ListedBook[]> {
  return (await request('/my-books')).json();
}

export async function fetchMyRecommendations(): Promise<Recommendation[]> {
  return (await request('/my-books/recommendations')).json();
}

export async function fetchSavedBook(id: number): Promise<SavedBook | null> {
  return (await (await request(`/my-books/${id}`)).json()).saved;
}

export async function saveBook(id: number, changes: Partial<SavedBook>): Promise<SavedBook> {
  return (await (await request(`/my-books/${id}`, 'PUT', changes)).json()).saved;
}

export async function removeBook(id: number): Promise<void> {
  await request(`/my-books/${id}`, 'DELETE');
}
