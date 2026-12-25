import { Account } from '../types';
import { request } from './request';

export async function fetchAccount(): Promise<Account | null> {
  return (await (await request('/account')).json()).account;
}

export async function signUp(details: { name: string; email: string; password: string }): Promise<Account> {
  return (await (await request('/account/signup', 'POST', details)).json()).account;
}

export async function logIn(details: { email: string; password: string }): Promise<Account> {
  return (await (await request('/account/login', 'POST', details)).json()).account;
}

export async function logOut(): Promise<void> {
  await request('/account/logout', 'POST');
}
