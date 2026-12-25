import type { NextConfig } from 'next';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api';

const nextConfig: NextConfig = {
  // Account requests go through this site so its own address holds the login cookie
  async rewrites() {
    return [
      { source: '/api/account', destination: `${API_URL}/account/` },
      { source: '/api/account/:action', destination: `${API_URL}/account/:action/` },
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
