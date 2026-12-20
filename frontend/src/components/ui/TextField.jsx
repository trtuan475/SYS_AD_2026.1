import { forwardRef, useId, useState } from 'react';
import Icon from '../Icon.jsx';

/**
 * Ô nhập dùng chung: label gắn htmlFor, dấu * cho trường bắt buộc, lỗi có chữ và aria-describedby.
 * multiline=true để thành textarea; type="password" có nút hiện/ẩn.
 */
const TextField = forwardRef(function TextField(
  { label, required, error, hint, multiline, type = 'text', id, className, ...rest },
  ref,
) {
  const autoId = useId();
  const inputId = id ?? autoId;
  const msgId = `${inputId}-msg`;
  const [reveal, setReveal] = useState(false);
  const isPassword = type === 'password';
  const common = {
    id: inputId,
    ref,
    className: `input${className ? ` ${className}` : ''}`,
    'aria-invalid': error ? 'true' : undefined,
    'aria-describedby': error || hint ? msgId : undefined,
    'aria-required': required || undefined,
    ...rest,
  };
  return (
    <div className="field">
      <label className="field__label" htmlFor={inputId}>
        {label}
        {required && <span className="field__req" aria-hidden="true">*</span>}
      </label>
      {multiline ? (
        <textarea {...common} />
      ) : isPassword ? (
        <div style={{ position: 'relative' }}>
          <input {...common} type={reveal ? 'text' : 'password'} style={{ paddingRight: 48 }} />
          <button
            type="button"
            className="icon-btn"
            onClick={() => setReveal((r) => !r)}
            aria-label={reveal ? 'Ẩn mật khẩu' : 'Hiện mật khẩu'}
            style={{ position: 'absolute', right: 4, top: 4, color: 'var(--color-muted)' }}
          >
            <Icon name={reveal ? 'eyeOff' : 'eye'} size={17} />
          </button>
        </div>
      ) : (
        <input {...common} type={type} />
      )}
      {(error || hint) && (
        <span id={msgId} className={`hint${error ? ' hint--error' : ''}`}>
          {error || hint}
        </span>
      )}
    </div>
  );
});

export default TextField;
