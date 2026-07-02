/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  // Data pages fetch the FastAPI backend at runtime (client-side), so the
  // production build never needs the API to be up.
};

module.exports = nextConfig;
