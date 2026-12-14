/**
 * Error with an HTTP status and a stable machine-readable code.
 * Throw it from controllers/services; errorHandler turns it into the shared error format.
 */
export class AppError extends Error {
  constructor(status, code, message, details) {
    super(message);
    this.status = status;
    this.code = code;
    this.details = details;
  }
}
