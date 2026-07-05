/** @type {import('next').NextConfig} */
const nextConfig = {
  // Enables strict React execution check guards to catch potential side-effects early
  reactStrictMode: true,

  // Configures network domain image optimizations if referencing external asset graphs
  images: {
    remotePatterns: [
      {
        protocol: 'http',
        hostname: 'localhost',
        port: '8000',
        pathname: '/**',
      },
    ],
  },
};

export default nextConfig;