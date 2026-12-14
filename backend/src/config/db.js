import mysql from 'mysql2/promise';
import { env } from './env.js';

let pool;

/** Shared MySQL connection pool, created on first use. */
export function getPool() {
  if (!pool) {
    pool = mysql.createPool({
      ...env.db,
      waitForConnections: true,
      connectionLimit: 10,
      connectTimeout: 3000,
    });
  }
  return pool;
}

export async function pingDb() {
  const [rows] = await getPool().query('SELECT 1 AS ok');
  return rows[0].ok === 1;
}
