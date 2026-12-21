import React from 'react';

// Shared surface styles for all ui/ inputs: every text field on the site is drawn by these (the
// contact form's look, 21 Dec 2026); its colours are the page's field tokens, so no container
// recolours them
export const INPUT_SURFACE_CLASS =
  'w-full rounded-md border-(length:--field-edge-width) border-field-edge bg-field text-colour4 shadow-input py-2 px-2 transition focus:outline-none focus:border-colour6 focus:ring-2 focus:ring-colour6 disabled:opacity-50 disabled:cursor-not-allowed aria-invalid:ring-2 aria-invalid:ring-status-critical';

function TextInput({
  refProp,
  type = 'text',
  id,
  name,
  value,
  onChange,
  onBlur,
  onFocus,
  onKeyDown,
  placeholder,
  required = false,
  disabled = false,
  readOnly = false,
  autoComplete,
  inputMode,
  autoCapitalize,
  spellCheck,
  min,
  max,
  step,
  maxLength,
  pattern,
  title,
  ariaInvalid = false,
  ariaDescribedBy,
  className = '',
  // Anything else an input takes (a combobox's role and aria-*, onClick, data-* marks)
  ...rest
}) {
  return (
    <input
      {...rest}
      ref={refProp}
      type={type}
      id={id}
      name={name}
      value={value}
      onChange={onChange}
      onBlur={onBlur}
      onFocus={onFocus}
      onKeyDown={onKeyDown}
      placeholder={placeholder}
      required={required}
      disabled={disabled}
      readOnly={readOnly}
      autoComplete={autoComplete}
      inputMode={inputMode}
      autoCapitalize={autoCapitalize}
      spellCheck={spellCheck}
      min={min}
      max={max}
      step={step}
      maxLength={maxLength}
      pattern={pattern}
      title={title}
      aria-invalid={ariaInvalid ? 'true' : 'false'}
      aria-describedby={ariaDescribedBy}
      className={`${INPUT_SURFACE_CLASS} ${className}`}
    />
  );
}

export default TextInput;
