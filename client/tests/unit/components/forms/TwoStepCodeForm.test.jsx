import React from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { act, cleanup, fireEvent, render } from '@testing-library/react';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import { AuthContext } from '@/auth/AuthContext';
import LoginForm from '@/components/forms/LoginForm';
import { authValue } from '../../pages/renderPage';

afterEach(cleanup);

// The sign-in form on its page, and where it went once signed in
function signInPage(auth) {
  return render(
    <AuthContext.Provider value={auth}>
      <MemoryRouter initialEntries={[{ pathname: '/login', state: { from: '/admin' } }]}>
        <Routes>
          <Route path='/login' element={<LoginForm />} />
          <Route path='/admin' element={<p data-arrived=''>Admin</p>} />
        </Routes>
      </MemoryRouter>
    </AuthContext.Provider>,
  );
}

const field = (id) => document.getElementById(id);
const type = (id, value) => fireEvent.change(field(id), { target: { name: field(id).name, value } });
const submit = () => act(async () => fireEvent.submit(document.querySelector('form')));
const codeStep = () => document.querySelector('[data-two-step-form]');

async function toCodeStep(auth) {
  signInPage(auth);
  type('email', 'staff@example.com');
  type('password', '12345678');
  await submit();
}

describe('signing in with two-step sign-in on', () => {
  it('asks for the app’s code once the password was right, then goes on where it was going', async () => {
    const auth = authValue({
      login: vi.fn(async () => ({ ok: false, twoStep: true })),
      verifyTwoStep: vi.fn(async () => ({ ok: true })),
    });
    await toCodeStep(auth);
    expect(auth.login).toHaveBeenCalledWith('staff@example.com', '12345678', false);
    expect(codeStep()).toBeTruthy();
    expect(field('two-step-code').getAttribute('autocomplete')).toBe('one-time-code');
    expect(field('two-step-code').getAttribute('inputmode')).toBe('numeric');
    expect(document.activeElement).toBe(field('two-step-code'));
    type('two-step-code', '123 456');
    await submit();
    expect(auth.verifyTwoStep).toHaveBeenCalledWith('123456', { backup: false });
    expect(document.querySelector('[data-arrived]')).toBeTruthy();
  });

  it('takes a backup code instead, and says what went wrong in the server’s words', async () => {
    const auth = authValue({
      login: vi.fn(async () => ({ ok: false, twoStep: true })),
      verifyTwoStep: vi.fn(async () => ({ ok: false, error: 'Invalid backup code' })),
    });
    await toCodeStep(auth);
    act(() => fireEvent.click([...codeStep().querySelectorAll('button')].find((b) => b.textContent === 'Use a backup code instead')));
    expect(codeStep().querySelector('label').textContent).toContain('Backup code');
    expect(field('two-step-code').getAttribute('inputmode')).toBe('text');
    type('two-step-code', 'abcde-fghij');
    await submit();
    expect(auth.verifyTwoStep).toHaveBeenCalledWith('abcde-fghij', { backup: true });
    expect(document.querySelector('[role="alert"]').textContent).toContain('Invalid backup code');
    expect(document.querySelector('[data-arrived]')).toBeNull();
  });

  it('asks for a code before sending an empty one', async () => {
    const auth = authValue({ login: vi.fn(async () => ({ ok: false, twoStep: true })), verifyTwoStep: vi.fn() });
    await toCodeStep(auth);
    await submit();
    expect(auth.verifyTwoStep).not.toHaveBeenCalled();
    expect(document.querySelector('[role="alert"]').textContent).toContain('Enter the 6-digit code your app shows.');
  });

  it('goes back to the password, the address kept and the password cleared', async () => {
    const auth = authValue({ login: vi.fn(async () => ({ ok: false, twoStep: true })) });
    await toCodeStep(auth);
    act(() => fireEvent.click([...codeStep().querySelectorAll('button')].find((b) => b.textContent === 'Start again with your password')));
    expect(codeStep()).toBeNull();
    expect(field('email').value).toBe('staff@example.com');
    expect(field('password').value).toBe('');
  });
});
