import { fetchBooksByGenre, fetchGenres, genreSlug } from '../../../../lib/api';
import BookList from '@/app/components/BookList';
import BackButton from '@/app/components/BackButton';
import Link from 'next/link';
import { notFound } from 'next/navigation';

export default async function GenrePage({
  params,
  searchParams,
}: {
  params: Promise<{ genre: string }>;
  searchParams: Promise<{ page?: string }>;
}) {
  const slug = genreSlug(decodeURIComponent((await params).genre));
  const page = Math.max(1, Number.parseInt((await searchParams).page ?? '1', 10) || 1);

  const name = (await fetchGenres()).find((genre) => genreSlug(genre) === slug);
  if (!name) notFound();

  // The API answers 404 for a page past the end
  const books = await fetchBooksByGenre(slug, page).catch(() => notFound());

  return (
    <div className="max-w-4xl mx-auto p-6">
      <BackButton />
      <BookList books={books.results} title={`${name} Books`} />

      <nav aria-label="Pages" className="flex justify-between mt-8">
        {books.previous ? <Link href={`/genre/${slug}?page=${page - 1}`}>← Previous</Link> : <span />}
        {books.next && <Link href={`/genre/${slug}?page=${page + 1}`}>Next →</Link>}
      </nav>
    </div>
  );
}
