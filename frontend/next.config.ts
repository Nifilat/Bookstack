import type { NextConfig } from 'next';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api';

const nextConfig: NextConfig = {
  // Requests about the reader go through this site so its own address holds the login cookie
  async rewrites() {
    return [
      { source: '/api/account', destination: `${API_URL}/account/` },
      { source: '/api/account/:action', destination: `${API_URL}/account/:action/` },
      { source: '/api/my-books', destination: `${API_URL}/my-books/` },
      { source: '/api/my-books/:id', destination: `${API_URL}/my-books/:id/` },
    ];
  },
  images: {
    // Covers never change once published
    minimumCacheTTL: 60 * 60 * 24 * 31,
    remotePatterns: [
      { protocol: 'https', hostname: 'covers.openlibrary.org' },
      { protocol: 'https', hostname: 'images-na.ssl-images-amazon.com' },
      { protocol: 'https', hostname: 'i.gr-assets.com' },
    ],
  },
};

export default nextConfig;
