import 'dotenv/config';

export const env = {
  nodeEnv: process.env.NODE_ENV ?? 'development',
  port: Number(process.env.PORT ?? 4000),
  corsOrigin: process.env.CORS_ORIGIN ?? 'http://localhost:5173',
  db: {
    host: process.env.DB_HOST ?? 'localhost',
    port: Number(process.env.DB_PORT ?? 3306),
    user: process.env.DB_USER ?? 'shop',
    password: process.env.DB_PASSWORD ?? 'shop',
    database: process.env.DB_NAME ?? 'clothing_shop',
    // MySQL 8 caching_sha2_password over a non-TLS connection needs the server's RSA key.
    // Enable only for local/dev databases (docker-compose sets it); use TLS in production.
    allowPublicKeyRetrieval: process.env.DB_ALLOW_PUBLIC_KEY_RETRIEVAL === 'true',
  },
};
