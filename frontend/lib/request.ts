// Requests about the signed-in reader. They go through this site (see next.config.ts) so the
// login cookie belongs to it: browsers block login cookies that belong to a different address.

export type FieldErrors = Record<string, string>;

export class RequestError extends Error {
  constructor(message: string, public fields: FieldErrors = {}) {
    super(message);
  }
}

function csrfToken(): string {
  return document.cookie.match(/(?:^|; )csrftoken=([^;]+)/)?.[1] ?? '';
}

async function readError(response: Response): Promise<RequestError> {
  const data = await response.json().catch(() => null);
  if (typeof data?.detail === 'string' && response.status !== 403) {
    return new RequestError(data.detail);
  }
  if (response.status === 400 && data) {
    const fields = Object.entries(data as Record<string, string[]>).map(([name, messages]) => [name, messages.join(' ')]);
    return new RequestError('', Object.fromEntries(fields));
  }
  return new RequestError('Something went wrong. Please refresh the page and try again.');
}

export async function request(path: string, method = 'GET', body?: object): Promise<Response> {
  let response: Response;
  try {
    response = await fetch(`/api${path}`, method === 'GET' ? undefined : {
      method,
      headers: { 'Content-Type': 'application/json', 'X-CSRFToken': csrfToken() },
      body: body && JSON.stringify(body),
    });
  } catch {
    throw new RequestError('We couldn’t connect. Check your internet and try again.');
  }
  if (!response.ok) throw await readError(response);
  return response;
}

// What to tell the reader when something fails
export function errorMessage(problem: unknown): string {
  return problem instanceof RequestError && problem.message ? problem.message : 'Something went wrong. Please try again.';
}
