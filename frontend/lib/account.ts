import { Account } from '../types';

// These go through this site (see next.config.ts) so the login cookie belongs to it.
// Browsers block login cookies that belong to a different address.
const ACCOUNT_URL = '/api/account';

export type FieldErrors = Record<string, string>;

export class AccountError extends Error {
  constructor(message: string, public fields: FieldErrors = {}) {
    super(message);
  }
}

function csrfToken(): string {
  return document.cookie.match(/(?:^|; )csrftoken=([^;]+)/)?.[1] ?? '';
}

async function readError(response: Response): Promise<AccountError> {
  const data = await response.json().catch(() => null);
  if (typeof data?.detail === 'string' && response.status !== 403) {
    return new AccountError(data.detail);
  }
  if (response.status === 400 && data) {
    const fields = Object.entries(data as Record<string, string[]>).map(([name, messages]) => [name, messages.join(' ')]);
    return new AccountError('', Object.fromEntries(fields));
  }
  return new AccountError('Something went wrong. Please refresh the page and try again.');
}

async function request(path: string, body?: object): Promise<Response> {
  let response: Response;
  try {
    response = await fetch(`${ACCOUNT_URL}${path}`, body && {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'X-CSRFToken': csrfToken() },
      body: JSON.stringify(body),
    });
  } catch {
    throw new AccountError('We couldn’t connect. Check your internet and try again.');
  }
  if (!response.ok) throw await readError(response);
  return response;
}

export async function fetchAccount(): Promise<Account | null> {
  return (await (await request('')).json()).account;
}

export async function signUp(details: { name: string; email: string; password: string }): Promise<Account> {
  return (await (await request('/signup', details)).json()).account;
}

export async function logIn(details: { email: string; password: string }): Promise<Account> {
  return (await (await request('/login', details)).json()).account;
}

export async function logOut(): Promise<void> {
  await request('/logout', {});
}
