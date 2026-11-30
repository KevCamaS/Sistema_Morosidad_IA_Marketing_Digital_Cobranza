const BASE_URL = import.meta.env.VITE_API_URL ?? '';
const REQUEST_TIMEOUT_MS = 20000;

class ApiError extends Error {
  constructor(message, status, data) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
    this.data = data;
  }
}

function getAuthHeaders() {
  const token = localStorage.getItem('mdni_token');
  return token ? { Authorization: `Bearer ${token}` } : {};
}

async function request(path, options = {}) {
  const { body, headers = {}, timeoutMs = REQUEST_TIMEOUT_MS, ...rest } = options;
  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), timeoutMs);

  const config = {
    ...rest,
    signal: controller.signal,
    headers: {
      ...getAuthHeaders(),
      ...headers,
    },
  };

  if (body instanceof FormData) {
    config.body = body;
  } else if (body !== undefined) {
    config.headers['Content-Type'] = 'application/json';
    config.body = JSON.stringify(body);
  }

  try {
    const response = await fetch(`${BASE_URL}${path}`, config);

    let data = null;
    const contentType = response.headers.get('content-type');
    if (contentType?.includes('application/json')) {
      data = await response.json();
    } else if (contentType?.includes('text/')) {
      data = await response.text();
    }

    if (!response.ok) {
      const isAuthRoute = path.includes('/api/auth/login') || path.includes('/api/auth/logout');
      if (response.status === 401 && !isAuthRoute) {
        localStorage.removeItem('mdni_token');
        localStorage.removeItem('mdni_user');
        if (window.location.pathname !== '/login') {
          window.location.href = '/login';
        }
      }

      const detail = typeof data === 'object' && data?.detail;
      const message =
        (typeof detail === 'string' && detail) ||
        (Array.isArray(detail) && detail.map((d) => d.msg || d).join(', ')) ||
        (typeof data === 'object' && data?.message) ||
        `Error ${response.status}`;
      throw new ApiError(message, response.status, data);
    }

    return data;
  } catch (err) {
    if (err instanceof ApiError) throw err;
    if (err?.name === 'AbortError') {
      throw new ApiError(
        'El servidor tardó demasiado en responder. Verifique que el backend esté activo.',
        0,
        null,
      );
    }
    throw new ApiError(
      'No se pudo conectar con el servidor. Verifique que el backend esté activo en el puerto 8000.',
      0,
      null,
    );
  } finally {
    clearTimeout(timeoutId);
  }
}

async function download(path, filename) {
  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), 60000);
  try {
    const response = await fetch(`${BASE_URL}${path}`, {
      method: 'GET',
      headers: getAuthHeaders(),
      signal: controller.signal,
    });
    if (!response.ok) {
      let message = `Error ${response.status}`;
      try {
        const data = await response.json();
        message = data?.detail || message;
      } catch {
        /* binary error body */
      }
      throw new ApiError(message, response.status, null);
    }
    const blob = await response.blob();
    const url = URL.createObjectURL(blob);
    const anchor = document.createElement('a');
    anchor.href = url;
    anchor.download = filename;
    document.body.appendChild(anchor);
    anchor.click();
    anchor.remove();
    URL.revokeObjectURL(url);
    return true;
  } catch (err) {
    if (err instanceof ApiError) throw err;
    if (err?.name === 'AbortError') {
      throw new ApiError('La descarga tardó demasiado. Intente nuevamente.', 0, null);
    }
    throw new ApiError('No se pudo descargar el archivo.', 0, null);
  } finally {
    clearTimeout(timeoutId);
  }
}

export const api = {
  get: (path) => request(path, { method: 'GET' }),
  post: (path, body) => request(path, { method: 'POST', body }),
  patch: (path, body) => request(path, { method: 'PATCH', body }),
  delete: (path) => request(path, { method: 'DELETE' }),
  download,
  upload: (path, file, extraFields = {}) => {
    const formData = new FormData();
    formData.append('file', file);
    Object.entries(extraFields).forEach(([key, value]) => {
      formData.append(key, value);
    });
    return request(path, { method: 'POST', body: formData, timeoutMs: 120000 });
  },
};

export { ApiError, BASE_URL };
export default api;
