import { pingDb } from '../config/db.js';

export function getHealth(_req, res) {
  res.json({ status: 'ok', service: 'clothing-shop-backend' });
}

export async function getDbHealth(_req, res) {
  try {
    await pingDb();
    res.json({ status: 'ok', db: 'up' });
  } catch (err) {
    res.status(503).json({ status: 'error', db: 'down', message: err.code ?? err.message });
  }
}
