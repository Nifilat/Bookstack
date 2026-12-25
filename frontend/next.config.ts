import type { NextConfig } from 'next';

const nextConfig: NextConfig = {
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
