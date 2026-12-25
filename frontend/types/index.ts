export interface Book {
  id: number;
  title: string;
  author: string;
  description: string;
  cover_image: string;
  // The API sends decimals as strings
  rating: string;
  genre: string;
  genres: string[];
  published_year: number | null;
  pages: number | null;
}

export interface Author {
  name: string;
  slug: string;
  book_count: number;
}

export interface BookPage {
  count: number;
  next: string | null;
  previous: string | null;
  results: Book[];
}

export interface Account {
  name: string;
  email: string;
  date_joined: string;
}
