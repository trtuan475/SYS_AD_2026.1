import { AppError } from '../utils/AppError.js';

/** Shared error format: { error: { code, message, details? } } (see docs/conventions.md). */
export function errorHandler(err, _req, res, _next) {
  const known = err instanceof AppError;
  const status = known ? err.status : 500;
  if (!known) console.error(err);
  res.status(status).json({
    error: {
      code: known ? err.code : 'INTERNAL_ERROR',
      message: known ? err.message : 'Internal server error',
      ...(known && err.details ? { details: err.details } : {}),
    },
  });
}
